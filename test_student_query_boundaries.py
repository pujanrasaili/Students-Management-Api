import unittest

from testing_utils import StudentApiTestCase


class TestLiteralSearch(StudentApiTestCase):

    def setUp(self):
        super().setUp()

        first = self.add_student(
            student_id="LITERAL001",
            first_name="Alice_100%/A",
            course="Data_100%/A"
        )

        second = self.add_student(
            student_id="LITERAL002",
            first_name="AliceX100Y",
            email="second@example.com",
            course="DataX100Y"
        )

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)

    def assert_literal_match(self, parameter, value):
        response = self.client.get(
            "/api/students",
            query_string={parameter: value},
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        self.assertEqual(data["total"], 1)

        ids = [
            student["student_id"] for student in data["students"]
        ]

        self.assertEqual(ids, ["LITERAL001"])

    def test_search_literal_percent(self):
        self.assert_literal_match("search", "100%")

    def test_search_literal_underscore(self):
        self.assert_literal_match("search", "Alice_")

    def test_course_literal_percent(self):
        self.assert_literal_match("course", "100%")

    def test_course_literal_underscore(self):
        self.assert_literal_match("course", "Data_")

    def test_case_insensitive_literal_search(self):
        self.assert_literal_match("search", "ALICE_")

    def test_literal_escape_character(self):
        for parameter in ("search", "course"):
            with self.subTest(parameter=parameter):
                self.assert_literal_match(parameter, "/")


class TestStudentIdBoundaries(StudentApiTestCase):

    def assert_missing_student(self, method, student_id):
        response = self.client.open(
            f"/api/students/{student_id}",
            method=method,
            headers=self.headers,
            json={"gpa": 3.8} if method == "PUT" else None
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.get_json(),
            {"message": "Resource not found"}
        )

    def test_oversized_id_get(self):
        self.assert_missing_student("GET", 2**63)

    def test_oversized_id_put(self):
        self.assert_missing_student("PUT", 2**63)

    def test_oversized_id_delete(self):
        self.assert_missing_student("DELETE", 2**63)

    def test_largest_supported_missing_id(self):
        self.assert_missing_student("GET", 2**63 - 1)

    def test_zero_id(self):
        self.assert_missing_student("GET", 0)


if __name__ == "__main__":
    unittest.main()
