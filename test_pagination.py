import unittest

from testing_utils import StudentApiTestCase


class TestPagination(StudentApiTestCase):

    def setUp(self):
        super().setUp()

        for number in range(1, 6):
            course = "Software Engineering" if number <= 3 else "Computer Science"

            response = self.add_student(
                student_id=f"TEST{number:03}",
                email=f"student{number}@example.com",
                course=course
            )

            self.assertEqual(response.status_code, 201)

    def get_students(self, params=""):
        return self.client.get(
            "/api/students" + params,
            headers=self.headers
        )

    def test_default_pagination(self):
        data = self.get_students().get_json()
        self.assertEqual(data["total"], 5)
        self.assertEqual(data["page"], 1)
        self.assertEqual(data["per_page"], 20)

    def test_first_page(self):
        data = self.get_students("?page=1&per_page=2").get_json()
        self.assertEqual(len(data["students"]), 2)
        self.assertEqual(data["pages"], 3)
        self.assertTrue(data["has_next"])
        self.assertFalse(data["has_prev"])

    def test_second_page_ordering(self):
        data = self.get_students("?page=2&per_page=2").get_json()
        ids = [student["student_id"] for student in data["students"]]
        self.assertEqual(ids, ["TEST003", "TEST004"])

    def test_last_page(self):
        data = self.get_students("?page=3&per_page=2").get_json()
        self.assertEqual(len(data["students"]), 1)
        self.assertFalse(data["has_next"])

    def test_out_of_range_page(self):
        data = self.get_students("?page=10&per_page=2").get_json()
        self.assertEqual(data["students"], [])
        self.assertEqual(data["total"], 5)

    def test_invalid_page(self):
        for value in ("0", "-1", "abc", "1000001"):
            with self.subTest(value=value):
                self.assertEqual(
                    self.get_students(f"?page={value}").status_code,
                    400
                )

    def test_invalid_page_size(self):
        for value in ("0", "-1", "abc", "101"):
            with self.subTest(value=value):
                self.assertEqual(
                    self.get_students(f"?per_page={value}").status_code,
                    400
                )

    def test_filter_with_pagination(self):
        data = self.get_students("?course=Software&per_page=2").get_json()
        self.assertEqual(data["total"], 3)
        self.assertEqual(len(data["students"]), 2)
        self.assertEqual(data["pages"], 2)


if __name__ == "__main__":
    unittest.main()
