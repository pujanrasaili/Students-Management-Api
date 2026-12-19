import unittest

from app import create_app
from models import db


def make_test_app():
    return create_app({
        "TESTING": True,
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
