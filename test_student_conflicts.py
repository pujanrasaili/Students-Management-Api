import unittest
from unittest.mock import patch

from sqlalchemy.exc import IntegrityError

from models import db
from testing_utils import StudentApiTestCase


class TestStudentConflicts(StudentApiTestCase):

    def create_two_students(self):
        first = self.add_student().get_json()["student"]

        second = self.add_student(
            student_id="TEST002",
            email="second@example.com"
        ).get_json()["student"]

        return first, second

    def test_duplicate_student_id(self):
        self.add_student()

        response = self.add_student(email="second@example.com")

        self.assertEqual(response.status_code, 400)
        self.assertIn("Student ID", response.get_json()["message"])

    def test_duplicate_email(self):
        self.add_student()

        response = self.add_student(student_id="TEST002")

        self.assertEqual(response.status_code, 400)
        self.assertIn("Email", response.get_json()["message"])

    def test_update_duplicate_student_id(self):
        first, second = self.create_two_students()

        response = self.client.put(
            f"/api/students/{second['id']}",
            json={"student_id": first["student_id"]},
            headers=self.headers
        )

        self.assertEqual(response.status_code, 400)

    def test_update_duplicate_email(self):
        first, second = self.create_two_students()

        response = self.client.put(
            f"/api/students/{second['id']}",
            json={"email": first["email"]},
            headers=self.headers
        )

        self.assertEqual(response.status_code, 400)

    def test_update_unchanged_unique_fields(self):
        student = self.add_student().get_json()["student"]

        response = self.client.put(
            f"/api/students/{student['id']}",
            json={
                "student_id": student["student_id"],
                "email": student["email"]
            },
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)

    def test_missing_student(self):
        for method in ("GET", "PUT", "DELETE"):
            with self.subTest(method=method):
                response = self.client.open(
                    "/api/students/99999",
                    method=method,
                    headers=self.headers,
                    json={"gpa": 3.5}
                )

                self.assertEqual(response.status_code, 404)

    def test_insert_integrity_error_rollback(self):
        error = IntegrityError("INSERT", {}, Exception("Conflict"))

        with patch.object(db.session, "commit", side_effect=error):
            response = self.add_student()

        self.assertEqual(response.status_code, 400)

        self.assertEqual(self.add_student().status_code, 201)

    def test_update_integrity_error_rollback(self):
        student = self.add_student().get_json()["student"]
        url = f"/api/students/{student['id']}"

        error = IntegrityError("UPDATE", {}, Exception("Conflict"))

        with patch.object(db.session, "commit", side_effect=error):
            response = self.client.put(
                url, json={"gpa": 3.9}, headers=self.headers
            )

        self.assertEqual(response.status_code, 400)

        existing = self.client.get(url, headers=self.headers)
        self.assertEqual(existing.get_json()["gpa"], 3.5)


if __name__ == "__main__":
    unittest.main()
