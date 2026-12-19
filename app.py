from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from flasgger import Swagger

from config import Config
from rate_limiter import limiter
from models import db
from auth import auth_bp
from routes import students_bp
from admin_commands import register_admin_commands


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(Config.load())

    if config_overrides:
        app.config.update(config_overrides)

    db.init_app(app)
    JWTManager(app)
    limiter.init_app(app)

    swagger_config = {
        "headers": [],
        "specs": [{
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True
        }],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/docs"
    }

    Swagger(app, config=swagger_config)

    app.register_blueprint(auth_bp)
    app.register_blueprint(students_bp)
    register_admin_commands(app)

    @app.route("/")
    def index():
        return jsonify({
            "message": "Student Management API",
            "author": "Pujan Rasaili | University of Bedfordshire",
            "version": "1.1.0",
            "docs": "/docs",
            "endpoints": {
                "register": "POST /api/register",
                "login": "POST /api/login",
                "students": "GET/POST /api/students",
                "student": "GET/PUT/DELETE /api/students/<id>",
                "stats": "GET /api/students/stats"
            }
        })

    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        return jsonify({"message": "Too many requests. Try again later."}), 429

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"message": "Resource not found"}), 404

    return app


app = create_app()


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=False)
