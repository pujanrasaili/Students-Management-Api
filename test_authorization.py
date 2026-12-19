import unittest

from models import db, User
from testing_utils import ApiTestCase


class TestAuthorization(ApiTestCase):

    def setUp(self):
        super().setUp()

        self.credentials = {
            "username": "testuser",
            "password": "TestPassword123"
        }

        response = self.client.post("/api/register", json={
            **self.credentials,
            "role": "admin"
        })

        self.assertEqual(response.status_code, 201)

        token = self.client.post(
            "/api/login", json=self.credentials
        ).get_json()["token"]

        self.headers = {"Authorization": f"Bearer {token}"}

    def set_role(self, role):
        result = self.app.test_cli_runner().invoke(
            args=["set-user-role", "testuser", role]
        )
        self.assertEqual(result.exit_code, 0, result.output)

    def test_registration_cannot_grant_admin_role(self):
        with self.app.app_context():
            user = User.query.filter_by(username="testuser").one()
            self.assertEqual(user.role, "pending")

    def test_pending_user_denied(self):
        response = self.client.get("/api/students", headers=self.headers)
        self.assertEqual(response.status_code, 403)

    def test_reader_can_view(self):
        self.set_role("reader")
        response = self.client.get("/api/students", headers=self.headers)
        self.assertEqual(response.status_code, 200)

    def test_reader_cannot_modify(self):
        self.set_role("reader")

        for method, url in [
            ("POST", "/api/students"),
            ("PUT", "/api/students/1"),
            ("DELETE", "/api/students/1")
        ]:
            with self.subTest(method=method):
                response = self.client.open(
                    url, method=method, headers=self.headers
                )
                self.assertEqual(response.status_code, 403)

    def test_admin_access(self):
        self.set_role("admin")
        response = self.client.get("/api/students", headers=self.headers)
        self.assertEqual(response.status_code, 200)

    def test_role_revocation(self):
        self.set_role("admin")
        self.set_role("pending")

        response = self.client.get("/api/students", headers=self.headers)
        self.assertEqual(response.status_code, 403)

    def test_deleted_account_denied(self):
        with self.app.app_context():
            user = User.query.filter_by(username="testuser").one()
            db.session.delete(user)
            db.session.commit()

        response = self.client.get("/api/students", headers=self.headers)
        self.assertEqual(response.status_code, 401)

    def test_create_admin_command(self):
        result = self.app.test_cli_runner().invoke(
            args=["create-admin", "localadmin"],
            input="TestPassword123\nTestPassword123\n"
        )

        self.assertEqual(result.exit_code, 0, result.output)

        with self.app.app_context():
            user = User.query.filter_by(username="localadmin").one()
            self.assertEqual(user.role, "admin")
            self.assertNotEqual(user.password, "TestPassword123")


if __name__ == "__main__":
    unittest.main()
