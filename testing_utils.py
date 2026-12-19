import unittest

from app import create_app
from models import db, User


def make_test_app():
    return create_app({
        "TESTING": True,
        "RATELIMIT_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECRET_KEY": "testing-only-secret",
        "JWT_SECRET_KEY": "testing-only-jwt-secret-not-for-production"
    })


def dispose_test_app(app):
    with app.app_context():
        db.session.remove()
        db.engine.dispose()


class ApiTestCase(unittest.TestCase):

    def setUp(self):
        self.app = make_test_app()
        self.addCleanup(dispose_test_app, self.app)
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()


def student_payload(**changes):
    data = {
        "student_id": "TEST001",
        "first_name": "Test",
        "last_name": "Student",
        "email": "student@example.com",
        "course": "Software Engineering",
        "year": 2,
        "gpa": 3.5
    }

    data.update(changes)
    return data


class StudentApiTestCase(ApiTestCase):

    def setUp(self):
        super().setUp()

        credentials = {
            "username": "testuser",
            "password": "TestPassword123"
        }

        registration = self.client.post(
            "/api/register", json=credentials
        )
        self.assertEqual(registration.status_code, 201)

        with self.app.app_context():
            user = User.query.filter_by(username="testuser").one()
            user.role = "admin"
            db.session.commit()

        login = self.client.post("/api/login", json=credentials)
        self.assertEqual(login.status_code, 200)

        token = login.get_json()["token"]
        self.headers = {"Authorization": f"Bearer {token}"}

    def add_student(self, **changes):
        return self.client.post(
            "/api/students",
            json=student_payload(**changes),
            headers=self.headers
        )
