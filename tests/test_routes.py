from unittest import TestCase
from service.models import db, Account
from service.routes import app
from service import talisman

BASE_URL = "/accounts"
HTTPS_ENVIRON = {"wsgi.url_scheme": "https"}


class TestAccountService(TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        talisman.force_https = False

    def setUp(self):
        db.session.query(Account).delete()
        db.session.commit()
        self.client = app.test_client()

    def _sample(self, name="John Doe"):
        return {"name": name, "email": "john@example.com", "address": "123 Main St", "phone_number": "555-1234"}

    def test_index_and_health(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_crud_accounts(self):
        resp = self.client.post(BASE_URL, json=self._sample(), content_type="application/json")
        self.assertEqual(resp.status_code, 201)
        acc_id = resp.get_json()["id"]
        self.assertEqual(self.client.get(f"{BASE_URL}/{acc_id}").status_code, 200)
        self.assertEqual(len(self.client.get(BASE_URL).get_json()), 1)
        updated = self._sample("Jane Doe")
        self.assertEqual(self.client.put(f"{BASE_URL}/{acc_id}", json=updated).get_json()["name"], "Jane Doe")
        self.assertEqual(self.client.delete(f"{BASE_URL}/{acc_id}").status_code, 204)
        self.assertEqual(self.client.get(f"{BASE_URL}/{acc_id}").status_code, 404)

    def test_errors_and_security(self):
        self.assertEqual(self.client.post(BASE_URL, json={"name": "bad"}).status_code, 400)
        self.assertEqual(self.client.post(BASE_URL, json=self._sample(), content_type="text/plain").status_code, 415)
        self.assertEqual(self.client.put(f"{BASE_URL}/0", json={}).status_code, 404)
        self.assertEqual(self.client.delete(BASE_URL).status_code, 405)
        resp = self.client.get("/", environ_overrides=HTTPS_ENVIRON)
        self.assertEqual(resp.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertEqual(resp.headers.get("Access-Control-Allow-Origin"), "*")
