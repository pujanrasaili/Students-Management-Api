import os
import unittest
from datetime import timedelta
from unittest.mock import patch

from config import Config
from testing_utils import make_test_app, dispose_test_app


class TestConfiguration(unittest.TestCase):

    def test_random_secret_keys(self):
        with patch.dict(os.environ, {}, clear=True):
            first = Config.load()
            second = Config.load()

        self.assertNotEqual(first["SECRET_KEY"], second["SECRET_KEY"])
        self.assertNotEqual(first["JWT_SECRET_KEY"], second["JWT_SECRET_KEY"])

    def test_independent_secret_keys(self):
        with patch.dict(os.environ, {}, clear=True):
            config = Config.load()

        self.assertNotEqual(config["SECRET_KEY"], config["JWT_SECRET_KEY"])
        self.assertGreaterEqual(len(config["JWT_SECRET_KEY"]), 64)

    def test_environment_secret_keys(self):
        with patch.dict(os.environ, {
            "SECRET_KEY": "example-test-secret",
            "JWT_SECRET_KEY": "example-test-jwt-secret"
        }):
            config = Config.load()

        self.assertEqual(config["SECRET_KEY"], "example-test-secret")
        self.assertEqual(config["JWT_SECRET_KEY"], "example-test-jwt-secret")

    def test_database_environment_override(self):
        with patch.dict(os.environ, {
            "DATABASE_URL": "sqlite:///custom.db"
        }):
            config = Config.load()

        self.assertEqual(
            config["SQLALCHEMY_DATABASE_URI"],
            "sqlite:///custom.db"
        )

    def test_debug_disabled(self):
        app = make_test_app()
        self.addCleanup(dispose_test_app, app)

        self.assertFalse(app.debug)

    def test_token_expiration(self):
        app = make_test_app()
        self.addCleanup(dispose_test_app, app)

        self.assertEqual(
            app.config["JWT_ACCESS_TOKEN_EXPIRES"],
            timedelta(hours=1)
        )


if __name__ == "__main__":
    unittest.main()
