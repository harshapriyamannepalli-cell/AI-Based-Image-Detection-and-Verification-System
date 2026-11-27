```python
import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database.db import close_db, init_db
from routes.health_routes import health_bp
from routes.predict_routes import predict_bp
from routes.history_routes import history_bp
from routes.auth_routes import auth_bp
from ml.model_loader import ModelLoader


def create_app(config_class=Config):
    """
    Application factory for the Flask backend.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    origins = [
        item.strip()
        for item in str(app.config.get("CORS_ORIGINS", "*")).split(",")
        if item.strip()
    ]

    # Updated CORS configuration
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": origins,
                "supports_credentials": True,
            }
        },
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "DELETE", "OPTIONS"]
    )

    app.teardown_appcontext(close_db)

    # Register API routes
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(predict_bp, url_prefix="/api")
    app.register_blueprint(history_bp, url_prefix="/api")

    @app.errorhandler(413)
    def request_entity_too_large(error):
        return jsonify({
            "error": "That file is too large for this prototype. Try a smaller image or a shorter video.",
            "code": "FILE_TOO_LARGE"
        }), 413

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "API endpoint not found.",
            "code": "NOT_FOUND"
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            "error": "An unexpected server error occurred.",
            "code": "INTERNAL_SERVER_ERROR"
        }), 500

    # Initialize database and ML model
    with app.app_context():
        init_db()

        try:
            ModelLoader.load_model()
        except Exception as e:
            print(f"[ModelLoader] Model pre-load warning: {e}")

    return app


app = create_app()


if __name__ == "__main__":
    print(f"Starting Veruscan AI backend on port {Config.PORT}...")
    app.run(
        host="0.0.0.0",
        port=Config.PORT,
        debug=Config.DEBUG
    )