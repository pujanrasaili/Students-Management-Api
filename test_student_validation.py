import unittest

from testing_utils import StudentApiTestCase, student_payload


class TestStudentValidation(StudentApiTestCase):

    def test_create_valid_student(self):
        response = self.add_student()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.get_json()["student"]["student_id"], "TEST001"
        )

    def test_missing_required_fields(self):
        for field in (
            "student_id", "first_name", "last_name",
            "email", "course", "year"
        ):
            with self.subTest(field=field):
                data = student_payload()
                del data[field]

                response = self.client.post(
                    "/api/students", json=data, headers=self.headers
                )

                self.assertEqual(response.status_code, 400)

    def test_invalid_text_fields(self):
        for changes in (
            {"first_name": ""},
            {"last_name": " "},
            {"course": 123},
            {"student_id": "A" * 21},
            {"first_name": "A" * 51}
        ):
            with self.subTest(changes=changes):
                self.assertEqual(
                    self.add_student(**changes).status_code, 400
                )

    def test_invalid_email(self):
        self.assertEqual(
            self.add_student(email="invalid-email").status_code, 400
        )

    def test_invalid_year(self):
        for year in (0, -1, 11, True, "2", 2.5):
            with self.subTest(year=year):
                self.assertEqual(
                    self.add_student(year=year).status_code, 400
                )

    def test_invalid_gpa(self):
        for gpa in (-1, 4.1, True, "3.5", float("nan"), float("inf")):
            with self.subTest(gpa=gpa):
                self.assertEqual(
                    self.add_student(gpa=gpa).status_code, 400
                )

    def test_unknown_fields(self):
        self.assertEqual(
            self.add_student(id=100, unknown="value").status_code, 400
        )

    def test_invalid_json_body(self):
        response = self.client.post(
            "/api/students", json=[], headers=self.headers
        )
        self.assertEqual(response.status_code, 400)

    def test_valid_partial_update(self):
        student = self.add_student().get_json()["student"]

        response = self.client.put(
            f"/api/students/{student['id']}",
            json={"gpa": 3.9},
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["student"]["gpa"], 3.9)

    def test_reject_database_id_change(self):
        student = self.add_student().get_json()["student"]

        response = self.client.put(
            f"/api/students/{student['id']}",
            json={"id": 999},
            headers=self.headers
        )

        self.assertEqual(response.status_code, 400)

    def test_empty_update(self):
        student = self.add_student().get_json()["student"]

        response = self.client.put(
            f"/api/students/{student['id']}",
            json={},
            headers=self.headers
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_update_preserves_data(self):
        student = self.add_student().get_json()["student"]
        url = f"/api/students/{student['id']}"

        response = self.client.put(
            url, json={"gpa": 9}, headers=self.headers
        )

        self.assertEqual(response.status_code, 400)

        current = self.client.get(url, headers=self.headers)
        self.assertEqual(current.get_json()["gpa"], 3.5)


if __name__ == "__main__":
    unittest.main()
