import os
import secrets
from datetime import timedelta


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    DEBUG = False
    RATELIMIT_HEADERS_ENABLED = True
    RATELIMIT_ENABLED = True

    @staticmethod
    def load():
        return {
            "RATELIMIT_STORAGE_URI": os.environ.get("RATELIMIT_STORAGE_URI") or "memory://",
            "SECRET_KEY": os.environ.get("SECRET_KEY") or secrets.token_hex(32),
            "JWT_SECRET_KEY": os.environ.get("JWT_SECRET_KEY") or secrets.token_hex(32),
            "SQLALCHEMY_DATABASE_URI": os.environ.get("DATABASE_URL") or "sqlite:///students.db"
        }
