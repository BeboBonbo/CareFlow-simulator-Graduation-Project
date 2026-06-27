from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger
from config import Config

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # ── CORS: allow the HTML frontend (file:// or any local origin) ──────────
    @app.after_request
    def _cors(response):
        response.headers["Access-Control-Allow-Origin"]  = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET,POST,PUT,DELETE,OPTIONS"
        return response

    @app.route("/api/ai/<path:path>", methods=["OPTIONS"])
    @app.route("/api/<path:path>", methods=["OPTIONS"])
    def _preflight(path):
        return "", 204
    # ────────────────────────────────────────────────────────────────────────

    # Swagger setup
    app.config['SWAGGER'] = {
        'title': 'Educational Management System API',
        'uiversion': 3,
        'specs_route': '/swagger'
    }
    Swagger(app)

    # Register blueprints (imported inside to avoid circular imports)
    from routes.curriculum import curriculum_bp
    from routes.dashboard import dashboard_bp
    from routes.cohort import cohort_bp
    from routes.ai_routes import ai_bp          # ← AI integration

    app.register_blueprint(curriculum_bp, url_prefix='/api/curriculum')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(cohort_bp, url_prefix='/api/cohorts')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')  # ← AI endpoints

    # Global Error Handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"success": False, "message": "Not Found"}), 404

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({"success": False, "message": "Server Error"}), 500

    @app.errorhandler(Exception)
    def handle_exception(e):
        return jsonify({"success": False, "message": str(e)}), 400

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        from models import *  # ensure models are loaded
        db.create_all()
    app.run(debug=True, port=5000)
