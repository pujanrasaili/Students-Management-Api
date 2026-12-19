from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from sqlalchemy.exc import IntegrityError

from models import db, User
from token_identity import account_fingerprint
from rate_limiter import limiter


auth_bp = Blueprint("auth", __name__)


def read_credentials(registration=False):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return None, None, "A JSON object is required"

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not username.strip():
        return None, None, "Username is required"

    if len(username) > 80:
        return None, None, "Username must not exceed 80 characters"

    if registration and username != username.strip():
        return None, None, "Username must not contain surrounding whitespace"

    if not isinstance(password, str) or not password:
        return None, None, "Password is required"

    if len(password) > 256:
        return None, None, "Password must not exceed 256 characters"

    if registration and (len(password) < 8 or not password.strip()):
        return None, None, "Password must contain at least 8 characters"

    return username, password, None


@auth_bp.route("/api/register", methods=["POST"])
@limiter.limit("3 per minute")
def register():
    username, password, error = read_credentials(registration=True)

    if error:
        return jsonify({"message": error}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"message": "User already exists"}), 400

    user = User(
        username=username,
        password=generate_password_hash(password),
        role="pending"
    )

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"message": "User registration conflict"}), 400

    return jsonify({"message": "User registered successfully"}), 201


@auth_bp.route("/api/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    username, password, error = read_credentials()

    if error:
        return jsonify({"message": error}), 400

    user = User.query.filter_by(username=username).first()

    if not user or not check_password_hash(user.password, password):
        return jsonify({"message": "Invalid credentials"}), 401

    token = create_access_token(
        identity=user.username,
        additional_claims={"account": account_fingerprint(user)}
    )

    return jsonify({
        "token": token,
        "message": "Login successful"
    }), 200
