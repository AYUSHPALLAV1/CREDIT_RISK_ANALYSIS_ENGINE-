"""Integration check for a disposable MySQL database only."""
import os
import secrets
import unittest


@unittest.skipUnless(os.environ.get("DISPOSABLE_MYSQL") == "1", "requires disposable database")
class DashboardTest(unittest.TestCase):
    def test_session(self):
        from app import app, init_db
        init_db()
        client = app.test_client()
        account = dict(email=secrets.token_hex(8) + "@example.invalid", password=secrets.token_hex(16))
        self.assertEqual(client.get("/dashboard").status_code, 302)
        response = client.post("/register", data=dict(account, age=30, monthly_income=50000,
                                                      employment_type="Salaried"))
        self.assertTrue(response.location.endswith("/login"))
        response = client.post("/login", data=account)
        self.assertTrue(response.location.endswith("/dashboard"))
        self.assertEqual(client.get("/dashboard").status_code, 200)
        client.get("/logout")
        self.assertEqual(client.get("/dashboard").status_code, 302)
