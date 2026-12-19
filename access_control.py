from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from models import User
from token_identity import matches_account_fingerprint


def student_access_required(*allowed_roles):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()

            user = User.query.filter_by(
                username=get_jwt_identity()
            ).first()

            if user is None:
                return jsonify({"message": "Account not found"}), 401

            if not matches_account_fingerprint(user, get_jwt().get("account")):
                return jsonify({"message": "Account credentials changed"}), 401

            if user.role not in allowed_roles:
                return jsonify({"message": "Access denied"}), 403

            return function(*args, **kwargs)

        return wrapper

    return decorate
