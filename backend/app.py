import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database.db import close_db, init_db
from routes.health_routes import health_bp
from routes.predict_routes import predict_bp
from routes.history_routes import history_bp
from ml.model_loader import ModelLoader

def create_app(config_class=Config):
    """
    Application factory for the Flask backend.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Enable CORS for React frontend
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Teardown database connection
    app.teardown_appcontext(close_db)

    # Register API Blueprints
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(predict_bp, url_prefix="/api")
    app.register_blueprint(history_bp, url_prefix="/api")

    # Global Error Handlers
    @app.errorhandler(413)
    def request_entity_too_large(error):
        return jsonify({
            "error": "File size exceeds the 16MB limit.",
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

    # Ensure database tables exist on launch
    with app.app_context():
        init_db()
        # Warmup ML model
        try:
            ModelLoader.load_model()
        except Exception as e:
            print(f"[ModelLoader] Model pre-load warning: {e}")

    return app

app = create_app()

if __name__ == "__main__":
    print(f"Starting AI Detector Backend on port {Config.PORT}...")
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
