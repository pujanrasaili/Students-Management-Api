import unittest

from app import create_app
from models import db
from testing_utils import dispose_test_app


class TestRateLimiting(unittest.TestCase):

    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "SECRET_KEY": "testing-only-secret",
            "JWT_SECRET_KEY": "testing-only-jwt-secret-not-for-production",
            "RATELIMIT_ENABLED": True,
            "RATELIMIT_STORAGE_URI": "memory://"
        })

        self.addCleanup(dispose_test_app, self.app)
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def login(self, ip="127.0.0.1"):
        return self.client.post(
            "/api/login",
            json={"username": "unknown", "password": "WrongPassword"},
            environ_overrides={"REMOTE_ADDR": ip}
        )

    def register(self, number):
        return self.client.post(
            "/api/register",
            json={
                "username": f"user{number}",
                "password": "TestPassword123"
            }
        )

    def test_login_allowed_within_limit(self):
        for _ in range(5):
            self.assertEqual(self.login().status_code, 401)

    def test_login_limit_exceeded(self):
        for _ in range(5):
            self.login()

        self.assertEqual(self.login().status_code, 429)

    def test_registration_allowed_within_limit(self):
        for number in range(3):
            self.assertEqual(self.register(number).status_code, 201)

    def test_registration_limit_exceeded(self):
        for number in range(3):
            self.register(number)

        self.assertEqual(self.register(4).status_code, 429)

    def test_rate_limit_json_response(self):
        for _ in range(5):
            self.login()

        response = self.login()

        self.assertTrue(response.is_json)
        self.assertIn("message", response.get_json())

    def test_retry_after_header(self):
        for _ in range(5):
            self.login()

        response = self.login()

        self.assertIn("Retry-After", response.headers)

    def test_separate_client_limits(self):
        for _ in range(5):
            self.login("192.0.2.1")

        self.assertEqual(self.login("192.0.2.1").status_code, 429)
        self.assertEqual(self.login("192.0.2.2").status_code, 401)

    def test_independent_endpoint_limits(self):
        for _ in range(5):
            self.login()

        self.assertEqual(self.register(1).status_code, 201)

    def test_public_index_unaffected(self):
        for _ in range(10):
            self.assertEqual(self.client.get("/").status_code, 200)


if __name__ == "__main__":
    unittest.main()
