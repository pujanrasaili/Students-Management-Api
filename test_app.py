import unittest

from testing_utils import ApiTestCase, make_test_app, dispose_test_app
from models import db, Student


class TestApplication(ApiTestCase):

    def test_index(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["message"],
            "Student Management API"
        )

    def test_unknown_route(self):
        response = self.client.get("/unknown")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(response.is_json)

    def test_students_requires_authentication(self):
        response = self.client.get("/api/students")
        self.assertEqual(response.status_code, 401)

    def test_swagger_spec_available(self):
        response = self.client.get("/apispec.json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.is_json)

    def test_database_isolation(self):
        with self.app.app_context():
            student = Student(
                student_id="TEST001",
                first_name="Test",
                last_name="Student",
                email="student@example.com",
                course="Software Engineering",
                year=1,
                gpa=3.5
            )

            db.session.add(student)
            db.session.commit()

            self.assertEqual(Student.query.count(), 1)

        other_app = make_test_app()
        self.addCleanup(dispose_test_app, other_app)

        with other_app.app_context():
            db.create_all()
            self.assertEqual(Student.query.count(), 0)


if __name__ == "__main__":
    unittest.main()
