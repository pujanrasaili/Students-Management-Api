import unittest

from app import create_app
from models import db, User
from token_identity import account_fingerprint
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash
from testing_utils import dispose_test_app


class TestStudentRateLimiting(unittest.TestCase):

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

            for role in ("admin", "reader", "pending"):
                db.session.add(User(
                    username=role,
                    password=generate_password_hash("TestPassword123"),
                    role=role
                ))

            db.session.commit()

            self.tokens = {
                role: create_access_token(
                    identity=role,
                    additional_claims={"account": account_fingerprint(
                        User.query.filter_by(username=role).one()
                    )}
                )
                for role in ("admin", "reader", "pending")
            }

    def send(self, method, path, role="admin", ip="127.0.0.1"):
        return self.client.open(
            path,
            method=method,
            json={} if method in ("POST", "PUT") else None,
            headers={
                "Authorization": f"Bearer {self.tokens[role]}"
            },
            environ_overrides={"REMOTE_ADDR": ip}
        )

    def check_limit(self, method, path, limit, expected):
        for _ in range(limit):
            response = self.send(method, path)
            self.assertEqual(response.status_code, expected)

        response = self.send(method, path)
        self.assertEqual(response.status_code, 429)
        self.assertTrue(response.is_json)

    def test_student_list_limit(self):
        self.check_limit("GET", "/api/students", 120, 200)

    def test_individual_student_limit(self):
        self.check_limit("GET", "/api/students/999", 120, 404)

    def test_create_student_limit(self):
        self.check_limit("POST", "/api/students", 30, 400)

    def test_update_student_limit(self):
        self.check_limit("PUT", "/api/students/999", 30, 404)

    def test_delete_student_limit(self):
        self.check_limit("DELETE", "/api/students/999", 30, 404)

    def test_statistics_limit(self):
        self.check_limit("GET", "/api/students/stats", 60, 200)

    def test_reader_can_access_students(self):
        response = self.send(
            "GET", "/api/students", role="reader"
        )
        self.assertEqual(response.status_code, 200)

    def test_reader_cannot_create_students(self):
        response = self.send(
            "POST", "/api/students", role="reader"
        )
        self.assertEqual(response.status_code, 403)

    def test_pending_account_remains_restricted(self):
        response = self.send(
            "GET", "/api/students", role="pending"
        )
        self.assertEqual(response.status_code, 403)

    def test_separate_client_limits(self):
        for _ in range(30):
            self.send("POST", "/api/students", ip="192.0.2.1")

        blocked = self.send(
            "POST", "/api/students", ip="192.0.2.1"
        )
        allowed = self.send(
            "POST", "/api/students", ip="192.0.2.2"
        )

        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(allowed.status_code, 400)


if __name__ == "__main__":
    unittest.main()
