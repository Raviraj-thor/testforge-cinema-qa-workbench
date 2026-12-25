import unittest, tempfile, os, secrets, io
from pathlib import Path
from qa_server import create_app, parse_sheet, case_from, ROOT
from openpyxl import Workbook
ORIGIN="http://127.0.0.1:8872"
os.environ.pop("QA_TEST_POSTGRES_URL",None)
C={"module":"Core CRM","role":"Admin","type":"Negative","scenario":"Disposable QA case","steps":"Submit invalid input","expected":"Validation","actual":"Incorrect behavior","status":"Fail","severity":"Major","priority":"P1","scope":"Workspace"}
B={"summary":"Manual QA defect","steps":"Reproduce","expected":"Works","actual":"Fails","severity":"Major","priority":"P2","status":"Open"}
class Tests(unittest.TestCase):
 def setUp(self):
    self.temp=tempfile.TemporaryDirectory(); self.pw=secrets.token_urlsafe(24)
    os.environ.update(QA_LOCAL_TEST="1",APP_ORIGIN=ORIGIN,QA_ADMIN_EMAIL="qa-test@example.test",QA_ADMIN_PASSWORD=self.pw,QA_TEST_DB=str(Path(self.temp.name)/"qa_isolated_test.sqlite3"))
    self.app=create_app();self.a=self.app.test_client();self.v=self.app.test_client();self.headers={"Origin":ORIGIN}
 def tearDown(self):self.temp.cleanup()
 def post(self,c,path,d):return c.post(path,json=d,headers=self.headers)
 def admin(self):self.assertEqual(self.post(self.a,"/api/login/admin",{"email":"qa-test@example.test","password":self.pw}).status_code,200)
 def viewer(self):self.assertEqual(self.post(self.v,"/api/login/viewer",{"name":"QA Viewer","email":"viewer@example.test","mobile":""}).status_code,200)
 def data(self,c):return c.get("/api/workspace").json
 def upload(self,client,name,data,expected=201):r=client.post("/api/import",data={"file":(io.BytesIO(data),name)},headers=self.headers);self.assertEqual(r.status_code,expected,r.json);return r.json
 def test_01_unauthenticated(self):
    self.assertEqual(self.a.get("/api/workspace").status_code,401);self.assertEqual(self.post(self.a,"/api/cases",C).status_code,401)
 def test_02_admin_invalid(self):self.assertEqual(self.post(self.a,"/api/login/admin",{"email":"qa-test@example.test","password":"wrong"}).status_code,401)
 def test_03_admin_login_cookie(self):
    r=self.post(self.a,"/api/login/admin",{"email":"qa-test@example.test","password":self.pw});self.assertEqual(r.status_code,200);self.assertIn("HttpOnly",r.headers["Set-Cookie"]);self.assertIn("SameSite=Strict",r.headers["Set-Cookie"]);self.assertEqual(self.a.get("/api/session").json["role"],"Admin")
 def test_04_viewer_invalid(self):
    for p in [{"name":"","email":"v@example.test"},{"name":"QA","email":"invalid"},{"name":"QA","email":"v@example.test","mobile":"123"},{"name":"123","email":"v@example.test"}]:self.assertEqual(self.post(self.v,"/api/login/viewer",p).status_code,400)
 def test_05_viewer_optional_mobile(self):self.viewer();self.assertEqual(self.v.get("/api/session").json["role"],"Viewer")
 def test_06_viewer_all_write_routes(self):
    self.viewer()
    for method,path in [("POST","/api/cases"),("PUT","/api/cases/AUTH-02"),("DELETE","/api/cases/AUTH-02"),("POST","/api/bugs"),("PUT","/api/bugs/VK-001"),("DELETE","/api/bugs/VK-001"),("POST","/api/import")]:
        self.assertEqual(self.v.open(path,method=method,json=C,headers=self.headers).status_code,403,(method,path))
    self.assertEqual(len(self.data(self.v)["cases"]),152)
 def test_07_origin_denied(self):
    self.admin();self.assertEqual(self.a.post("/api/cases",json=C,headers={"Origin":"https://another.example"}).status_code,403)
 def test_08_fail_auto_link(self):
    self.admin();r=self.post(self.a,"/api/cases",C);self.assertEqual(r.status_code,201);res=r.json;self.assertTrue(res["linkedBug"]);d=self.data(self.a);self.assertEqual(len(d["cases"]),153);self.assertEqual(len(d["bugs"]),5);bug=next(x for x in d["bugs"] if x["id"]==res["linkedBug"]);self.assertEqual(bug["cases"],res["case"]["id"]);self.assertEqual(bug["actual"],C["actual"]);self.assertEqual(bug["steps"],C["steps"])
 def test_09_edit_fail_no_duplicate(self):
    self.admin();p={**C,"status":"Pass"};rc=self.post(self.a,"/api/cases",p).json["case"];ident=rc["id"];self.assertEqual(len(self.data(self.a)["bugs"]),4)
    r=self.a.put("/api/cases/"+ident,json=C,headers=self.headers);self.assertEqual(r.status_code,200);self.assertEqual(len(self.data(self.a)["bugs"]),5)
    self.a.put("/api/cases/"+ident,json=C,headers=self.headers);self.assertEqual(len(self.data(self.a)["bugs"]),5)
 def test_10_required_actual(self):
    self.admin();self.assertEqual(self.post(self.a,"/api/cases",{**C,"actual":""}).status_code,400);self.assertEqual(len(self.data(self.a)["cases"]),152)
 def test_11_bug_crud(self):
    self.admin();r=self.post(self.a,"/api/bugs",B);self.assertEqual(r.status_code,201);ident=r.json["bug"]["id"];self.assertEqual(self.a.put("/api/bugs/"+ident,json={**B,"summary":"Edited"},headers=self.headers).status_code,200);self.assertEqual(self.a.delete("/api/bugs/"+ident,headers=self.headers).status_code,200);self.assertEqual(len(self.data(self.a)["bugs"]),4)
 def test_12_case_delete_preserves_bug(self):
    self.admin();r=self.post(self.a,"/api/cases",C).json;ident=r["case"]["id"];bug=r["linkedBug"];self.assertEqual(self.a.delete("/api/bugs/"+bug,headers=self.headers).status_code,409);self.assertEqual(self.a.delete("/api/cases/"+ident,headers=self.headers).status_code,200);d=self.data(self.a);self.assertEqual(len(d["cases"]),152);self.assertEqual(len(d["bugs"]),5);self.assertEqual(next(x for x in d["bugs"] if x["id"]==bug)["cases"],"")
 def test_13_csv_import(self):
    self.admin();r=self.upload(self.a,"qa.csv",b"Scenario,Steps,Expected Result,Actual Result,Result\nPass case,Do,Works,Works,Pass\nFail case,Do,Works,Fails,Fail\n");self.assertEqual(r["imported"],2);self.assertEqual(r["bugsCreated"],1)
 def test_14_invalid_import_atomic(self):
    self.admin();self.upload(self.a,"invalid.csv",b"Scenario,Steps,Expected Result,Actual Result,Result\nGood,Do,Works,Works,Pass\nBad,Do,Works,,Fail\n",400);d=self.data(self.a);self.assertEqual(len(d["cases"]),152);self.assertEqual(len(d["bugs"]),4)
 def test_15_xlsx_import(self):
    self.admin();w=Workbook();s=w.active;s.append(["Scenario","Steps","Expected Result","Actual Result","Result"]);s.append(["Excel failed case","Do","Good","Bad","Fail"]);buf=io.BytesIO();w.save(buf);r=self.upload(self.a,"qa.xlsx",buf.getvalue());self.assertEqual(r["bugsCreated"],1)
 def test_16_workbook_all_cases(self):
    rs=parse_sheet((ROOT/"evidence/Valkarei_CRM_QA_Workbook.xlsx").read_bytes(),"workbook.xlsx");cases=[case_from(c) for _,c in rs];self.assertEqual(len(cases),152);self.assertEqual(sum(x["status"]=="Fail" for x in cases),4)
 def test_17_formula_rejected(self):
    self.admin();self.upload(self.a,"formula.csv",b"Scenario,Steps,Expected Result\n=1+1,Do,Works\n",400)
 def test_18_session_restart_persists(self):
    self.admin();r=self.post(self.a,"/api/cases",{**C,"status":"Pass"});ident=r.json["case"]["id"];cookie=self.a.get_cookie("qa_session").value;app2=create_app();c2=app2.test_client();c2.set_cookie("qa_session",cookie);self.assertEqual(c2.get("/api/session").json["role"],"Admin");self.assertIn(ident,{x["id"] for x in self.data(c2)["cases"]})
 def test_19_logout_revokes(self):
    self.viewer();cookie=self.v.get_cookie("qa_session").value;self.assertEqual(self.post(self.v,"/api/logout",{}).status_code,200);self.v.set_cookie("qa_session",cookie);self.assertEqual(self.v.get("/api/workspace").status_code,401)
 def test_20_evidence_and_redirection(self):
    self.assertEqual(self.a.get("/").status_code,200);self.assertEqual(self.a.get("/testforge-qa-toolkit.html").status_code,200);self.assertEqual(self.a.get("/evidence/Valkarei_CRM_QA_Workbook.xlsx").status_code,401);self.viewer();self.assertEqual(self.v.get("/evidence/Valkarei_CRM_QA_Workbook.xlsx").status_code,200)
 def test_21_baseline_immutable(self):
    self.admin();self.a.put("/api/cases/AUTH-02",json={**C,"status":"Pass"},headers=self.headers);d=self.data(self.a);self.assertEqual(next(x for x in d["baseline"]["cases"] if x["id"]=="AUTH-02")["scenario"],"Admin login")
 def test_22_production_tls_and_database_guard(self):
    os.environ["QA_LOCAL_TEST"]="0";os.environ["APP_ORIGIN"]="https://qa-example.invalid";os.environ["NEON_HOST"]="test.neon.tech"
    synthetic="postgresql://qa_valkarie_owner:synthetic@test.neon.tech/qa_valkarie"
    for url in (synthetic+"?sslmode=require",synthetic+"?sslmode=disable",synthetic+"?sslmode=verify-full&host=another.neon.tech",synthetic.replace("/qa_valkarie","/valkarei_demo")+"?sslmode=verify-full",synthetic.replace("qa_valkarie_owner","neondb_owner")+"?sslmode=verify-full",synthetic.replace("test.neon.tech","different.neon.tech")+"?sslmode=verify-full"):
        os.environ["DATABASE_URL"]=url
        with self.assertRaisesRegex(RuntimeError,"dedicated Neon database"):create_app()
    os.environ["QA_LOCAL_TEST"]="1";os.environ["APP_ORIGIN"]=ORIGIN
    os.environ.pop("DATABASE_URL",None);os.environ.pop("NEON_HOST",None)
if __name__=="__main__":unittest.main(verbosity=2)
