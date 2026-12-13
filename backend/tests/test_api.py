"""PrepX backend API tests.

Runs the real Flask app against an in-memory MongoDB (mongomock), so no
database, internet connection or API key is needed.

    cd backend
    pip install -r requirements.txt -r requirements-dev.txt
    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import mongomock  # noqa: E402
import pymongo  # noqa: E402

pymongo.MongoClient = mongomock.MongoClient  # must happen before the app is imported
os.environ.update(MONGO_URI="mongodb://test", DB_NAME="prepx_test", JWT_SECRET_KEY="t" * 40)
os.environ.pop("GEMINI_API_KEY", None)
os.environ["CORS_ORIGINS"] = "http://localhost:5173"

import app as prepx_app  # noqa: E402

PASSWORD = "Passw0rd123"


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = prepx_app.app.test_client()
        cls.token = cls.signup("student@example.com")

    @classmethod
    def signup(cls, email):
        cls.c.post("/api/register", json={"name": "Test Student", "email": email, "password": PASSWORD})
        r = cls.c.post("/api/login", json={"email": email, "password": PASSWORD})
        return r.get_json()["token"]

    def setUp(self):
        import security
        security._hits.clear()  # the in-memory rate limiter would otherwise throttle the test run

    def call(self, method, path, body=None, token="default"):
        token = self.token if token == "default" else token
        kw = {"headers": {"Authorization": f"Bearer {token}"}} if token else {}
        if body is not None:
            kw["json"] = body
        r = getattr(self.c, method)("/api" + path, **kw)
        return r.status_code, r.get_json(silent=True)

    # ---- public + auth
    def test_health(self):
        self.assertEqual(self.call("get", "/health", token=None)[0], 200)

    def test_register_rules(self):
        s, _ = self.call("post", "/register", {"name": "A", "email": "x@y.com", "password": PASSWORD}, token=None)
        self.assertEqual(s, 400)  # name too short
        s, _ = self.call("post", "/register", {"name": "Abc", "email": "bad", "password": PASSWORD}, token=None)
        self.assertEqual(s, 400)  # bad email
        s, _ = self.call("post", "/register", {"name": "Abc", "email": "x@y.com", "password": "short"}, token=None)
        self.assertEqual(s, 400)  # weak password
        s, _ = self.call("post", "/register", {"name": "Test Student", "email": "student@example.com", "password": PASSWORD}, token=None)
        self.assertEqual(s, 409)  # duplicate email

    def test_login_and_protection(self):
        s, _ = self.call("post", "/login", {"email": "student@example.com", "password": "wrong-pass1"}, token=None)
        self.assertEqual(s, 401)
        self.assertEqual(self.call("get", "/me", token=None)[0], 401)
        s, d = self.call("get", "/me")
        self.assertEqual((s, d["email"]), (200, "student@example.com"))

    # ---- careers / roadmap / streak
    def test_paths_roadmap_streak(self):
        s, d = self.call("get", "/careers/catalog", token=None)
        self.assertEqual((s, len(d["paths"])), (200, 6))
        self.assertEqual(self.call("post", "/my-paths", {"path_id": "full-stack"})[0], 201)
        self.assertEqual(self.call("post", "/my-paths", {"path_id": "full-stack"})[0], 409)
        self.assertEqual(self.call("put", "/active-path", {"path_id": "full-stack"})[0], 200)
        s, d = self.call("get", "/roadmap/full-stack")
        self.assertEqual(s, 200)
        mid = d["modules"][0]["id"]
        self.assertEqual(self.call("post", "/roadmap/full-stack/toggle", {"module_id": mid})[1]["done"], True)
        s, d = self.call("get", "/streak")
        self.assertEqual((s, d["today_done"]), (200, True))
        self.assertEqual(self.call("post", "/roadmap/full-stack/toggle", {"module_id": "nope"})[0], 400)

    # ---- practice modules
    def test_dsa(self):
        s, d = self.call("get", "/dsa")
        self.assertEqual(s, 200)
        tid = d["topics"][0]["id"]
        qid = self.call("get", f"/dsa/{tid}")[1]["questions"][0]["id"]
        s, d = self.call("post", f"/dsa/{tid}/toggle", {"question_id": qid, "field": "solved"})
        self.assertEqual((s, d["value"]), (200, True))
        self.assertEqual(self.call("post", f"/dsa/{tid}/toggle", {"question_id": "zz", "field": "solved"})[0], 400)

    def test_aptitude_and_core(self):
        s, d = self.call("get", "/aptitude")
        cat = d["categories"][0]["id"]
        qs = self.call("get", f"/aptitude/{cat}")[1]["questions"]
        s, d = self.call("post", f"/aptitude/{cat}/answer", {"question_id": qs[0]["id"], "choice": 0})
        self.assertEqual(s, 200)
        self.assertIn("correct", d)
        s, d = self.call("get", "/core")
        self.assertEqual(s, 200)
        sid = d["subjects"][0]["id"]
        self.assertEqual(self.call("get", f"/core/{sid}")[0], 200)

    def test_companies_and_mock(self):
        s, d = self.call("get", "/companies")
        self.assertEqual(s, 200)
        cid = d["companies"][0]["id"]
        self.assertEqual(self.call("get", f"/companies/{cid}")[0], 200)
        types = self.call("get", "/mock/types", token=None)[1]
        tid = (types.get("types") or list(types.values())[0])[0]["id"]
        s, d = self.call("post", "/mock/start", {"type": tid})
        self.assertEqual(s, 201)
        sid = d["session_id"]
        for _ in range(5):
            s, d = self.call("post", f"/mock/session/{sid}/answer", {"answer": "A short practice answer", "rating": 2})
            self.assertEqual(s, 200)
        self.assertTrue(d["finished"])
        self.assertEqual(self.call("get", "/mock/session/not-an-id")[0], 404)

    # ---- productivity modules
    def test_planner_crud_and_isolation(self):
        s, d = self.call("post", "/planner/tasks", {"title": "Revise arrays", "category": "DSA", "date": "2026-12-13", "minutes": 30})
        self.assertEqual(s, 201)
        tid = d["task"]["id"]
        s, d = self.call("put", f"/planner/tasks/{tid}", {"status": "completed"})
        self.assertEqual((s, d["task"]["status"]), (200, "completed"))
        other = self.signup("other@example.com")
        self.assertEqual(self.call("delete", f"/planner/tasks/{tid}", token=other)[0], 404)
        self.assertEqual(self.call("delete", f"/planner/tasks/{tid}")[0], 200)
        self.assertEqual(self.call("get", "/planner/tasks")[0], 400)  # date range required

    def test_jobs_resume_profile_analytics(self):
        s, d = self.call("post", "/jobs", {"company": "Acme", "role": "SDE", "status": "Applied", "applied_date": "2026-12-10"})
        self.assertEqual(s, 201)
        jid = d["job"]["id"]
        self.assertEqual(self.call("put", f"/jobs/{jid}", {"status": "Shortlisted"})[0], 200)
        self.assertEqual(self.call("delete", f"/jobs/{jid}")[0], 200)
        self.assertEqual(self.call("get", "/resume")[0], 200)
        self.assertEqual(self.call("get", "/profile")[0], 200)
        self.assertEqual(self.call("get", "/analytics")[0], 200)
        self.assertEqual(self.call("put", "/profile/name", {"name": "X"})[0], 400)

    # ---- AI mentor (no key in tests)
    
    def test_mentor_without_key(self):
        from unittest import mock

        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
            s, d = self.call("post", "/mentor/chat", {"message": "hello"})

        self.assertEqual(s, 500)
        self.assertIn("not set", d["message"])
        self.assertEqual(self.call("post", "/mentor/chat", {"message": ""})[0], 400)
        self.assertEqual(self.call("get", "/mentor/history")[0], 200)

    def test_mentor_with_mocked_ai(self):
        from unittest import mock

        fake = mock.Mock(status_code=200)
        fake.json.return_value = {"candidates": [{"content": {"parts": [{"text": "Practice arrays daily."}]}}]}
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "fake-key-for-test"}), mock.patch("mentor.requests.post", return_value=fake):
            s, d = self.call("post", "/mentor/chat", {"message": "How do I start DSA?"})
        self.assertEqual((s, d["reply"]), (200, "Practice arrays daily."))
        hist = self.call("get", "/mentor/history")[1]["messages"]
        self.assertEqual(hist[-1]["role"], "mentor")
        self.assertEqual(self.call("post", "/mentor/clear", {})[0], 200)

    def test_unique_email_index(self):
        info = prepx_app.db["users"].index_information()
        self.assertTrue(any(v.get("unique") for k, v in info.items() if "email" in k))


if __name__ == "__main__":
    unittest.main()
