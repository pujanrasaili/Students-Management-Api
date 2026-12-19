import unittest

from werkzeug.security import check_password_hash

from test_app import make_test_app
from models import db, User


class TestAuthentication(unittest.TestCase):

    def setUp(self):
        self.app = make_test_app()
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def register(self, username="testuser", password="TestPassword123"):
        return self.client.post("/api/register", json={
            "username": username,
            "password": password
        })

    def test_successful_registration(self):
        self.assertEqual(self.register().status_code, 201)

    def test_password_is_hashed(self):
        self.register()

        with self.app.app_context():
            user = User.query.filter_by(username="testuser").first()

            self.assertNotEqual(user.password, "TestPassword123")
            self.assertTrue(
                check_password_hash(user.password, "TestPassword123")
            )

    def test_duplicate_registration(self):
        self.register()
        self.assertEqual(self.register().status_code, 400)

    def test_missing_fields(self):
        for data in ({}, {"username": "test"}, {"password": "Password123"}):
            with self.subTest(data=data):
                response = self.client.post("/api/register", json=data)
                self.assertEqual(response.status_code, 400)

    def test_invalid_input_types(self):
        for username, password in [
            (123, "Password123"),
            ("test", 123),
            (None, "Password123")
        ]:
            with self.subTest(username=username, password=password):
                self.assertEqual(
                    self.register(username, password).status_code, 400
                )

    def test_invalid_usernames(self):
        for username in ("", "   ", " test ", "a" * 81):
            with self.subTest(username=username):
                self.assertEqual(
                    self.register(username=username).status_code, 400
                )

    def test_invalid_password_lengths(self):
        for password in ("short", " " * 8, "a" * 257):
            with self.subTest(password=password):
                self.assertEqual(
                    self.register(password=password).status_code, 400
                )

    def test_malformed_json(self):
        response = self.client.post(
            "/api/register",
            data="{invalid}",
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertTrue(response.is_json)

    def test_successful_login(self):
        self.register()

        response = self.client.post("/api/login", json={
            "username": "testuser",
            "password": "TestPassword123"
        })

        self.assertEqual(response.status_code, 200)
        token = response.get_json()["token"]

        protected = self.client.get("/api/students", headers={
            "Authorization": f"Bearer {token}"
        })

        self.assertEqual(protected.status_code, 200)

    def test_incorrect_password(self):
        self.register()

        response = self.client.post("/api/login", json={
            "username": "testuser",
            "password": "WrongPassword123"
        })

        self.assertEqual(response.status_code, 401)

    def test_invalid_login_body(self):
        response = self.client.post("/api/login", json=[])
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
