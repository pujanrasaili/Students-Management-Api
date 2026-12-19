import unittest

from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash

from models import db, User
from testing_utils import ApiTestCase


class TestTokenIdentity(ApiTestCase):

    def setUp(self):
        super().setUp()

        self.credentials = {
            "username": "identityuser",
            "password": "TestPassword123"
        }

        response = self.client.post(
            "/api/register", json=self.credentials
        )
        self.assertEqual(response.status_code, 201)

        with self.app.app_context():
            user = User.query.filter_by(username="identityuser").one()
            user.role = "admin"
            db.session.commit()

        self.token = self.login()

    def login(self):
        response = self.client.post(
            "/api/login", json=self.credentials
        )
        self.assertEqual(response.status_code, 200)
        return response.get_json()["token"]

    def access(self, token):
        return self.client.get(
            "/api/students",
            headers={"Authorization": f"Bearer {token}"}
        )

    def recreate_account(self):
        with self.app.app_context():
            user = User.query.filter_by(username="identityuser").one()
            db.session.delete(user)
            db.session.commit()

            db.session.add(User(
                username="identityuser",
                password=generate_password_hash("TestPassword123"),
                role="admin"
            ))
            db.session.commit()

    def test_current_token_accepted(self):
        self.assertEqual(self.access(self.token).status_code, 200)

    def test_recreated_account_rejects_old_token(self):
        self.recreate_account()
        self.assertEqual(self.access(self.token).status_code, 401)

    def test_recreated_account_accepts_new_token(self):
        self.recreate_account()
        self.assertEqual(self.access(self.login()).status_code, 200)

    def test_password_change_invalidates_token(self):
        with self.app.app_context():
            user = User.query.filter_by(username="identityuser").one()
            user.password = generate_password_hash("NewPassword123")
            db.session.commit()

        self.assertEqual(self.access(self.token).status_code, 401)

    def test_legacy_token_without_fingerprint_rejected(self):
        with self.app.app_context():
            token = create_access_token(identity="identityuser")

        self.assertEqual(self.access(token).status_code, 401)

    def test_incorrect_fingerprint_rejected(self):
        with self.app.app_context():
            token = create_access_token(
                identity="identityuser",
                additional_claims={"account": "incorrect"}
            )

        self.assertEqual(self.access(token).status_code, 401)


if __name__ == "__main__":
    unittest.main()
