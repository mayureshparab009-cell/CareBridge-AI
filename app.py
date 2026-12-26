"""CareBridge AI — Flask Application Factory and Entrypoint."""
import logging
import os
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from config import CONFIG_MAP
from database.db import db, login_manager, csrf
from database.models import User


def create_app(config_name: str | None = None) -> Flask:
    env_name = config_name or os.environ.get("FLASK_ENV", "development")
    config_cls = CONFIG_MAP.get(env_name, CONFIG_MAP["development"])

    app = Flask(__name__)
    app.config.from_object(config_cls)

    # Ensure required local directories exist
    instance_dir = Path(app.root_path) / "instance"
    instance_dir.mkdir(parents=True, exist_ok=True)
    for folder in (
        app.config["UPLOAD_FOLDER"],
        app.config["REPORTS_FOLDER"],
        app.config["SAMPLE_DOCS_FOLDER"],
    ):
        Path(folder).mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO if not app.debug else logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id: str):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    # Register blueprints
    from routes.main_routes import main_bp
    from routes.auth_routes import auth_bp
    from routes.patient_routes import patient_bp
    from routes.caregiver_routes import caregiver_bp
    from routes.hospital_routes import hospital_bp
    from routes.document_routes import document_bp
    from routes.care_routes import care_bp
    from routes.report_routes import report_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(caregiver_bp)
    app.register_blueprint(hospital_bp)
    app.register_blueprint(document_bp)
    app.register_blueprint(care_bp)
    app.register_blueprint(report_bp)

    # Security response headers
    @app.after_request
    def set_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    # Context globals
    @app.context_processor
    def inject_globals():
        return {
            "app_name": app.config["APP_NAME"],
            "app_tagline": app.config["TAGLINE"],
            "supported_languages": app.config["SUPPORTED_LANGUAGES"],
        }

    # Custom error handlers (safe: never leak stack traces or patient info)
    @app.errorhandler(403)
    def forbidden(_e):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Access denied."}), 403
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_e):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Resource not found."}), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def file_too_large(_e):
        msg = f"Uploaded file exceeds the maximum allowed size of {app.config['MAX_UPLOAD_MB']} MB."
        if request.path.startswith("/api/"):
            return jsonify({"error": msg}), 413
        return render_template("errors/500.html", message=msg), 413

    @app.errorhandler(500)
    def server_error(err):
        db.session.rollback()
        app.logger.exception("Unhandled server error: %s", err)
        if request.path.startswith("/api/"):
            return jsonify({"error": "An internal error occurred. Please try again."}), 500
        return render_template("errors/500.html"), 500

    # CLI commands
    @app.cli.command("init-db")
    def init_db_command():
        """Create all database tables."""
        with app.app_context():
            db.create_all()
        print("Database tables initialized successfully.")

    @app.cli.command("seed-demo")
    def seed_demo_command():
        """Generate synthetic sample PDFs and populate demonstration records."""
        from database.seed import seed_demo_data
        with app.app_context():
            db.create_all()
            seed_demo_data(app)
        print("Synthetic demo data seeded successfully.")

    # Auto-create schema for frictionless local startup
    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=app.config["DEBUG"])
