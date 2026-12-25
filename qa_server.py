import csv, io, ipaddress, json, os, re, secrets, sqlite3, time, hashlib, zipfile, threading
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from flask import Flask, request, jsonify, send_from_directory, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.middleware.proxy_fix import ProxyFix
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
SEED = json.loads((ROOT / "data/qa-data.json").read_text(encoding="utf-8"))
CASE_FIELDS = ("module","role","type","scenario","preconditions","steps","expected","actual","status","severity","priority","evidence","scope")
BUG_FIELDS = ("summary","cases","environment","preconditions","steps","expected","actual","reproduction","evidence","impact","recommendation","severity","priority","status","fix","retest")
STATUS = {"Pass","Fail","Blocked","Not Run"}
SEVERITY = {"Critical","Major","Minor","Trivial","N/A","Medium","High","Low"}
PRIORITY = {"P0","P1","P2","P3","P4","N/A"}
EMAIL = re.compile(r"^[^@\s]{1,100}@[^@\s.]+(?:\.[^@\s.]+)+$")
ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{0,39}$")
SESSION_SECONDS = 8 * 3600
MAX_IMPORT_ROWS = 500
MAX_RECORDS = 4000

class Invalid(ValueError): pass
class Conflict(ValueError): pass

def clean(v, label, maxlen=12000, required=False):
    if v is None: v = ""
    if not isinstance(v,(str,int,float)): raise Invalid(f"{label} must be text.")
    v = str(v).strip()
    if len(v)>maxlen: raise Invalid(f"{label} is too long (maximum {maxlen} characters).")
    if required and not v: raise Invalid(f"{label} is required.")
    return v

def case_from(payload):
    if not isinstance(payload,dict): raise Invalid("Invalid test case.")
    c = {k:clean(payload.get(k), k, 400 if k in ("scenario","module","role","type","scope") else 12000, k in ("scenario","module","role","type","steps","expected")) for k in CASE_FIELDS}
    c["status"] = c["status"] or "Not Run"
    c["severity"] = c["severity"] or "N/A"
    c["priority"] = c["priority"] or "P2"
    c["scope"] = c["scope"] or "Workspace"
    if c["status"] not in STATUS: raise Invalid("Choose a valid test result.")
    if c["severity"] not in SEVERITY: raise Invalid("Choose a valid severity.")
    if c["priority"] not in PRIORITY: raise Invalid("Choose a valid priority.")
    if c["status"] == "Fail" and not c["actual"]: raise Invalid("Actual result is required for a failed case.")
    return c

def bug_from(payload, state):
    if not isinstance(payload,dict): raise Invalid("Invalid bug report.")
    b = {k:clean(payload.get(k), k, 400 if k in ("summary","cases","status","priority","severity") else 12000, k in ("summary","steps","expected","actual")) for k in BUG_FIELDS}
    b["severity"] = b["severity"] or "Major"; b["priority"] = b["priority"] or "P2"
    b["status"] = b["status"] or "Open"
    b["fix"] = b["fix"] or "Not fixed"; b["retest"] = b["retest"] or "Pending"
    if b["severity"] not in SEVERITY or b["priority"] not in PRIORITY: raise Invalid("Invalid severity or priority.")
    if b["status"] not in {"Open","In progress","Resolved","Closed","Reopened","Intermittent; passed rerun"}: raise Invalid("Choose a valid defect status.")
    if b["cases"]:
        ids = [x.strip().upper() for x in b["cases"].split(",") if x.strip()]
        if any(x not in {c["id"] for c in state["cases"]} for x in ids): raise Invalid("Linked case IDs must exist.")
        b["cases"] = ", ".join(dict.fromkeys(ids))
    return b

def new_id(state, key, prefix):
    seq = state.setdefault("next", {"case":1,"bug":1})
    existing = {x["id"] for x in state["cases" if key=="case" else "bugs"]}
    while True:
        ident = f"{prefix}-{seq[key]:04d}"; seq[key]+=1
        if ident not in existing: return ident

def link_failure(state, case):
    if case["status"] != "Fail": return None
    existing = next((b for b in state["bugs"] if b["id"] == case.get("defect") or case["id"] in [x.strip() for x in b.get("cases","").split(",")]), None)
    if existing:
        case["defect"] = existing["id"]; return existing["id"]
    bug_id = new_id(state,"bug","BUG")
    bug = {"id":bug_id,"summary":case["scenario"],"cases":case["id"],"environment":f'{case["module"]} / {case["role"]}',"preconditions":case["preconditions"],"steps":case["steps"],"expected":case["expected"],"actual":case["actual"],"reproduction":"Reported from failed test case; verify during retest.","evidence":case["evidence"],"impact":"","recommendation":"","severity":case["severity"] if case["severity"]!="N/A" else "Major","priority":case["priority"],"status":"Open","fix":"Not fixed","retest":"Pending","generated":True}
    state["bugs"].append(bug); case["defect"]=bug_id
    return bug_id

def initial_state():
    import copy
    return {"cases":copy.deepcopy(SEED["cases"]),"bugs":copy.deepcopy(SEED["bugs"]),"next":{"case":1,"bug":1}}

def create_app():
    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = 5*1024*1024
    local = os.environ.get("QA_LOCAL_TEST") == "1"
    test_pg_url = os.environ.get("QA_TEST_POSTGRES_URL", "") if local else ""
    sqlite_test = local and not test_pg_url
    origin = os.environ.get("APP_ORIGIN","").rstrip("/")
    admin = os.environ.get("QA_ADMIN_EMAIL","").strip().lower()
    password = os.environ.get("QA_ADMIN_PASSWORD","")
    if not admin or not password or not origin: raise RuntimeError("Required QA configuration missing.")
    if not local:
        o=urlsplit(origin)
        if o.scheme!="https" or not o.hostname or o.path or o.query or o.fragment or o.username or o.password: raise RuntimeError("Production origin must be an HTTPS origin.")
    # Environment-supplied credential; never returned, logged, or embedded in client.
    password_hash = generate_password_hash(password, method="scrypt")
    if local:
        if not origin.startswith("http://127.0.0.1:"): raise RuntimeError("Local test must bind loopback.")
        if test_pg_url:
            test_parsed=urlsplit(test_pg_url)
            if test_parsed.hostname!="127.0.0.1" or test_parsed.path!="/qa_valkarie_test" or not test_parsed.port or test_parsed.port<50000:
                raise RuntimeError("Only a dedicated loopback QA PostgreSQL test cluster is allowed.")
            import psycopg
        else:
            db_file = Path(os.environ["QA_TEST_DB"]).resolve()
            if db_file.name != "qa_isolated_test.sqlite3": raise RuntimeError("Only isolated QA test database is allowed.")
    else:
        url = os.environ.get("DATABASE_URL","")
        parsed = urlsplit(url); params=parse_qs(parsed.query,keep_blank_values=True)
        expected_host=os.environ.get("NEON_HOST","")
        if (parsed.scheme not in {"postgres","postgresql"} or parsed.path != "/qa_valkarie" or parsed.username != "qa_valkarie_owner" or not parsed.password or not parsed.hostname or parsed.hostname != expected_host or not expected_host.endswith(".neon.tech") or parsed.port not in (None,5432) or params.get("sslmode") != ["verify-full"] or set(params)-{"sslmode","channel_binding"} or params.get("channel_binding",["require"]) != ["require"]):
            raise RuntimeError("QA requires its dedicated Neon database and verify-full TLS.")
        import psycopg, certifi
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

    @contextmanager
    def db(write=False):
        conn=sqlite3.connect(str(db_file), timeout=10) if sqlite_test else (psycopg.connect(test_pg_url,connect_timeout=10) if local else psycopg.connect(url,sslrootcert=certifi.where(),connect_timeout=10))
        try:
            if sqlite_test and write: conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback(); raise
        finally: conn.close()

    def sql(conn, statement, args=()):
        return conn.execute(statement if sqlite_test else statement.replace("?", "%s"),args)

    with db(True) as conn:
        sql(conn,"CREATE TABLE IF NOT EXISTS qa_workspace(id integer PRIMARY KEY, payload text NOT NULL)")
        sql(conn,"CREATE TABLE IF NOT EXISTS qa_session(token text PRIMARY KEY, role text NOT NULL, name text NOT NULL, expires bigint NOT NULL)")
        sql(conn,"INSERT INTO qa_workspace(id,payload) VALUES(1,?) ON CONFLICT(id) DO NOTHING",(json.dumps(initial_state(),ensure_ascii=False),))
        sql(conn,"DELETE FROM qa_session WHERE expires < ?",(int(time.time()),))

    def state_read(conn, locked=False):
        suffix=" FOR UPDATE" if locked and not sqlite_test else ""
        return json.loads(sql(conn,"SELECT payload FROM qa_workspace WHERE id=1"+suffix).fetchone()[0])
    def state_save(conn,state):
        if len(state["cases"])+len(state["bugs"])>MAX_RECORDS: raise Invalid("Workspace record limit reached.")
        sql(conn,"UPDATE qa_workspace SET payload=? WHERE id=1",(json.dumps(state,ensure_ascii=False),))
    def digest(token): return hashlib.sha256(token.encode()).hexdigest()
    def session():
        token=request.cookies.get("qa_session","")
        if not token or len(token)>128: return None
        with db() as conn:
            row=sql(conn,"SELECT role,name,expires FROM qa_session WHERE token=?",(digest(token),)).fetchone()
        return {"role":row[0],"name":row[1]} if row and row[2]>int(time.time()) else None
    def issue(role,name):
        token=secrets.token_urlsafe(32); old=request.cookies.get("qa_session","")
        with db(True) as conn:
            sql(conn,"DELETE FROM qa_session WHERE expires < ?",(int(time.time()),))
            if old and len(old)<=128: sql(conn,"DELETE FROM qa_session WHERE token=?",(digest(old),))
            sql(conn,"INSERT INTO qa_session(token,role,name,expires) VALUES(?,?,?,?)",(digest(token),role,name,int(time.time())+SESSION_SECONDS))
        r=make_response(jsonify(role=role,name=name));r.set_cookie("qa_session",token,max_age=SESSION_SECONDS,httponly=True,secure=not local,samesite="Strict",path="/")
        return r
    def need_admin():
        s=session()
        if not s: return jsonify(error="Please sign in."),401
        if s["role"]!="Admin": return jsonify(error="Only Admin has access to add, edit, delete or import records."),403
        return None
    def need_session():
        if not session(): return jsonify(error="Please sign in."),401
        return None
    def payload():
        d=request.get_json(silent=True)
        if not isinstance(d,dict): raise Invalid("Enter valid JSON.")
        return d

    throttle={}; guard=threading.Lock()
    def limited(key, maximum, seconds=600):
        now=time.monotonic()
        with guard:
            if len(throttle)>5000:
                for k,v in list(throttle.items()):
                    if not v or v[-1]<now-seconds: throttle.pop(k,None)
                if len(throttle)>5000:return True
            h=[t for t in throttle.get(key,[]) if t>now-seconds]
            if len(h)>=maximum: return True
            h.append(now);throttle[key]=h
            return False

    @app.before_request
    def protect():
        if request.method in ("POST","PUT","PATCH","DELETE"):
            if request.headers.get("Origin")!=origin: return jsonify(error="Request origin denied."),403

    @app.after_request
    def headers(r):
        r.headers["X-Content-Type-Options"]="nosniff"
        r.headers["X-Frame-Options"]="DENY"
        r.headers["Referrer-Policy"]="no-referrer"
        r.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        if request.path.startswith("/api/") or request.path in ("/","/index.html","/testforge-qa-toolkit.html"): r.headers["Cache-Control"]="no-store"
        return r

    @app.errorhandler(Invalid)
    def bad(e): return jsonify(error=str(e)),400
    @app.errorhandler(Conflict)
    def conflict(e): return jsonify(error=str(e)),409
    @app.errorhandler(413)
    def large(e): return jsonify(error="Upload is larger than 5 MB."),413
    @app.errorhandler(Exception)
    def err(e):
        from werkzeug.exceptions import HTTPException
        if isinstance(e,HTTPException): return jsonify(error=e.description), e.code
        app.logger.error("QA operation failed (%s).",type(e).__name__)
        return jsonify(error="The service could not complete the request. Please retry."),500

    @app.get("/health")
    def health():
        with db() as c: sql(c,"SELECT 1")
        return jsonify(status="ok")
    @app.get("/")
    @app.get("/index.html")
    @app.get("/testforge-qa-toolkit.html")
    def index(): return send_from_directory(ROOT,"index.html")
    @app.get("/app.js")
    @app.get("/styles.css")
    def assets(): return send_from_directory(ROOT,request.path[1:])
    @app.get("/api/session")
    def session_status(): return jsonify(session() or {"role":None})
    @app.post("/api/login/admin")
    def admin_login():
        if limited("admin:"+str(request.remote_addr),8) or limited("admin:global",40):
            return jsonify(error="Too many attempts. Try again in 10 minutes."),429
        data=payload(); entered=clean(data.get("email"),"Email",150).lower()
        pw=data.get("password","")
        if not isinstance(pw,str) or len(pw)>256: raise Invalid("Invalid password.")
        valid=check_password_hash(password_hash,pw)
        if entered!=admin or not valid: return jsonify(error="Invalid admin email or password."),401
        return issue("Admin","Administrator")
    @app.post("/api/login/viewer")
    def viewer_login():
        if limited("viewer:"+str(request.remote_addr),30):
            return jsonify(error="Too many attempts. Try again later."),429
        data=payload(); name=clean(data.get("name"),"Name",80,True); email=clean(data.get("email"),"Email",160,True); mobile=clean(data.get("mobile"),"Mobile",25)
        if not any(ch.isalpha() for ch in name) or any(ch.isdigit() for ch in name): raise Invalid("Enter a valid name.")
        if not EMAIL.fullmatch(email): raise Invalid("Enter a valid email address.")
        if mobile and not re.fullmatch(r"[6-9][0-9]{9}",mobile): raise Invalid("Enter a valid 10-digit Indian mobile number or leave it blank.")
        # Email and phone are validated, not used as identity proof or retained.
        return issue("Viewer",name)
    @app.post("/api/logout")
    def logout():
        token=request.cookies.get("qa_session","")
        if token and len(token)<=128:
            with db(True) as c: sql(c,"DELETE FROM qa_session WHERE token=?",(digest(token),))
        r=make_response(jsonify(ok=True));r.delete_cookie("qa_session",path="/",secure=not local,httponly=True,samesite="Strict");return r
    @app.get("/api/workspace")
    def workspace():
        denial=need_session()
        if denial:return denial
        with db() as c: st=state_read(c)
        return jsonify({"cases":st["cases"],"bugs":st["bugs"],"baseline":SEED})
    @app.get("/evidence/<name>")
    def evidence(name):
        denial=need_session()
        if denial:return denial
        if name not in {"Valkarei_CRM_QA_Workbook.xlsx","test-cases.csv","defects.csv"}:return jsonify(error="Not found."),404
        return send_from_directory(ROOT/"evidence",name,as_attachment=True)
    @app.post("/api/cases")
    def add_case():
        if (d:=need_admin()):return d
        fields=case_from(payload())
        with db(True) as c:
            st=state_read(c,True); rec={**fields,"id":new_id(st,"case","TC"),"defect":"","retest":"Not retested"};st["cases"].append(rec);bug=link_failure(st,rec);state_save(c,st)
        return jsonify(case=rec,linkedBug=bug),201
    @app.put("/api/cases/<ident>")
    def edit_case(ident):
        if (d:=need_admin()):return d
        fields=case_from(payload())
        with db(True) as c:
            st=state_read(c,True); rec=next((x for x in st["cases"] if x["id"]==ident),None)
            if not rec:return jsonify(error="Case not found."),404
            rec.update(fields);bug=link_failure(st,rec);state_save(c,st)
        return jsonify(case=rec,linkedBug=bug)
    @app.delete("/api/cases/<ident>")
    def delete_case(ident):
        if (d:=need_admin()):return d
        with db(True) as c:
            st=state_read(c,True); rec=next((x for x in st["cases"] if x["id"]==ident),None)
            if not rec:return jsonify(error="Case not found."),404
            st["cases"].remove(rec)
            for b in st["bugs"]:
                b["cases"]=", ".join(x.strip() for x in b.get("cases","").split(",") if x.strip()!=ident and x.strip())
            state_save(c,st)
        return jsonify(ok=True)
    @app.post("/api/bugs")
    def add_bug():
        if (d:=need_admin()):return d
        data=payload()
        with db(True) as c:
            st=state_read(c,True); rec={**bug_from(data,st),"id":new_id(st,"bug","BUG")};st["bugs"].append(rec)
            for case in st["cases"]:
                if case["id"] in rec["cases"].split(", ") and not case.get("defect"):case["defect"]=rec["id"]
            state_save(c,st)
        return jsonify(bug=rec),201
    @app.put("/api/bugs/<ident>")
    def edit_bug(ident):
        if (d:=need_admin()):return d
        data=payload()
        with db(True) as c:
            st=state_read(c,True); rec=next((x for x in st["bugs"] if x["id"]==ident),None)
            if not rec:return jsonify(error="Bug not found."),404
            fields=bug_from(data,st)
            linked=set(fields["cases"].split(", "))
            for case in st["cases"]:
                if case.get("defect")==ident and case["id"] not in linked and case["status"]=="Fail":raise Conflict("Keep the link to the failed case or change that case's status first.")
            rec.update(fields)
            for case in st["cases"]:
                if case["id"] in linked and not case.get("defect"):case["defect"]=ident
                elif case.get("defect")==ident and case["id"] not in linked:case["defect"]=""
            state_save(c,st)
        return jsonify(bug=rec)
    @app.delete("/api/bugs/<ident>")
    def delete_bug(ident):
        if (d:=need_admin()):return d
        with db(True) as c:
            st=state_read(c,True); rec=next((x for x in st["bugs"] if x["id"]==ident),None)
            if not rec:return jsonify(error="Bug not found."),404
            if any(x.get("defect")==ident and x["status"]=="Fail" for x in st["cases"]):raise Conflict("A failed case links to this bug. Change its result or delete the case first.")
            st["bugs"].remove(rec)
            for case in st["cases"]:
                if case.get("defect")==ident:case["defect"]=""
            state_save(c,st)
        return jsonify(ok=True)

    @app.post("/api/import")
    def import_cases():
        if (d:=need_admin()):return d
        file=request.files.get("file")
        if not file or not file.filename:raise Invalid("Choose a CSV or XLSX spreadsheet.")
        raw=file.read(5*1024*1024+1)
        if len(raw)>5*1024*1024:raise Invalid("File exceeds 5 MB.")
        rows=parse_sheet(raw,file.filename)
        data=[]
        for line,row in rows:
            try:data.append(case_from(row))
            except Invalid as ex:raise Invalid(f"{line}: {ex}")
        if not data:raise Invalid("Spreadsheet has no test case rows.")
        with db(True) as c:
            st=state_read(c,True); added=[]; before=len(st["bugs"])
            # Every imported row is assigned a new workspace ID; original evidence untouched.
            for fields in data:
                rec={**fields,"id":new_id(st,"case","TC"),"defect":"","retest":"Not retested"}
                st["cases"].append(rec);link_failure(st,rec);added.append(rec["id"])
            state_save(c,st)
        return jsonify(imported=len(added),ids=added,bugsCreated=len(st["bugs"])-before),201
    return app

ALIASES={
 "scenario":"scenario","testscenario":"scenario","title":"scenario","testcasetitle":"scenario","description":"scenario",
 "module":"module","area":"module","testarea":"module","role":"role","testtype":"type","type":"type","preconditions":"preconditions","precondition":"preconditions","testdata":"preconditions",
 "steps":"steps","stepstoreproduce":"steps","teststeps":"steps","expected":"expected","expectedresult":"expected","actual":"actual","actualresult":"actual","actualresultobservation":"actual",
 "status":"status","result":"status","testresult":"status","severity":"severity","priority":"priority","evidence":"evidence","evidenceenvironment":"evidence","scope":"scope"}
ALIASES.update({"preconditionstestdata":"preconditions","executionstatus":"status","severitydefect":"severity","environmentevidence":"evidence","actualresultobservation":"actual"})
def parse_sheet(raw,filename):
    ext=Path(filename).suffix.lower()
    wb=None
    try:
        if ext==".csv":
            records=csv.reader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
            sources=[("CSV",records)]
        elif ext==".xlsx":
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if sum(x.file_size for x in z.infolist())>40*1024*1024 or len(z.infolist())>2000:raise Invalid("Expanded workbook is too large.")
            wb=load_workbook(io.BytesIO(raw),read_only=True,data_only=False,keep_links=False)
            sources=[(ws.title,ws.iter_rows(values_only=True)) for ws in wb.worksheets if not ws.max_column or ws.max_column<=100]
        else:raise Invalid("Only .csv and .xlsx files are supported.")
        result=[]; found=False
        for sheet,records in sources:
            fields=None; start=0
            for line, row in enumerate(records,1):
                if line>20:break
                if len(row)>100:raise Invalid("Too many spreadsheet columns.")
                keys=[ALIASES.get(re.sub(r"[^a-z0-9]","",str(x or "").lower())) for x in row]
                if {"scenario","steps","expected"}.issubset(keys):
                    fields=keys;start=line;found=True;break
            if fields is None:continue
            for line,row in enumerate(records,start+1):
                if line-start>MAX_IMPORT_ROWS+100:raise Invalid(f"{sheet}: spreadsheet exceeds 500 rows.")
                if len(row)>100:raise Invalid(f"{sheet} row {line}: too many columns.")
                if not any(v is not None and str(v).strip() for v in row):continue
                if len(result)>=MAX_IMPORT_ROWS:raise Invalid("Spreadsheet exceeds 500 test cases.")
                values={key:str(x if x is not None else "").strip() for key,x in zip(fields,row) if key}
                if not any(values.values()):continue
                if any(x.startswith("=") for x in values.values()):raise Invalid(f"{sheet} row {line}: formula cells are not supported; use plain text.")
                for key,default in (("module","Imported"),("role","Admin"),("type","Functional / Boundary")):
                    if not values.get(key):values[key]=default
                if values.get("status"):
                    normalized={"pass":"Pass","passed":"Pass","fail":"Fail","failed":"Fail","blocked":"Blocked","not run":"Not Run","not executed":"Not Run","notrun":"Not Run"}.get(values["status"].lower().strip())
                    if not normalized:raise Invalid(f"{sheet} row {line}: invalid result.")
                    values["status"]=normalized
                values["scope"]="Workspace";result.append((f"{sheet} row {line}",values))
        if not found:raise Invalid("No worksheet has Scenario, Steps and Expected Result headers.")
        return result
    except Invalid:raise
    except Exception as exc:raise Invalid("Spreadsheet could not be read. Use a valid UTF-8 CSV or XLSX file.") from exc
    finally:
        if wb:wb.close()

if __name__=="__main__":
    from waitress import serve
    app=create_app()
    local=os.environ.get("QA_LOCAL_TEST")=="1"
    serve(app,host="127.0.0.1" if local else "0.0.0.0",port=int(os.environ.get("PORT","8080")),threads=4)
