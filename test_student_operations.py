import unittest

from testing_utils import StudentApiTestCase, student_payload


class TestStudentOperations(StudentApiTestCase):

    def test_get_student_by_id(self):
        student = self.add_student().get_json()["student"]

        response = self.client.get(
            f"/api/students/{student['id']}",
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), student)

    def test_delete_student(self):
        student = self.add_student().get_json()["student"]
        url = f"/api/students/{student['id']}"

        response = self.client.delete(url, headers=self.headers)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get(url, headers=self.headers).status_code,
            404
        )

    def test_default_gpa(self):
        data = student_payload()
        del data["gpa"]

        response = self.client.post(
            "/api/students", json=data, headers=self.headers
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["student"]["gpa"], 0.0)

    def test_search_by_name(self):
        self.add_student(first_name="Alice")

        self.add_student(
            student_id="TEST002",
            email="bob@example.com",
            first_name="Bob"
        )

        response = self.client.get(
            "/api/students?search=alice",
            headers=self.headers
        )

        self.assertEqual(response.get_json()["total"], 1)
        self.assertEqual(
            response.get_json()["students"][0]["first_name"], "Alice"
        )

    def test_search_by_student_id(self):
        self.add_student()

        response = self.client.get(
            "/api/students?search=TEST001",
            headers=self.headers
        )

        self.assertEqual(response.get_json()["total"], 1)

    def test_empty_statistics(self):
        response = self.client.get(
            "/api/students/stats", headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "total_students": 0,
            "average_gpa": 0,
            "students_per_course": {}
        })

    def test_statistics_calculation(self):
        self.add_student(gpa=3.0)

        self.add_student(
            student_id="TEST002",
            email="second@example.com",
            course="Computer Science",
            gpa=4.0
        )

        response = self.client.get(
            "/api/students/stats", headers=self.headers
        )

        data = response.get_json()

        self.assertEqual(data["total_students"], 2)
        self.assertEqual(data["average_gpa"], 3.5)
        self.assertEqual(data["students_per_course"], {
            "Software Engineering": 1,
            "Computer Science": 1
        })

    def test_unauthenticated_operations(self):
        endpoints = [
            ("GET", "/api/students"),
            ("GET", "/api/students/1"),
            ("GET", "/api/students/stats"),
            ("POST", "/api/students"),
            ("PUT", "/api/students/1"),
            ("DELETE", "/api/students/1")
        ]

        for method, url in endpoints:
            with self.subTest(method=method, url=url):
                response = self.client.open(url, method=method)
                self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
