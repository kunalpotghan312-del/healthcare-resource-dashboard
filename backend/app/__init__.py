from flask import Flask
from app.config import Config
from app.extensions import db, jwt, cors, migrate
from app.routes.auth_routes import auth_bp
from app.routes.resource_routes import resource_bp
from app.routes.patient_routes import patient_bp
from app.routes.allocation_routes import allocation_bp
from app.routes.dashboard_routes import dashboard_bp
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    migrate.init_app(app, db)
    app.register_blueprint(auth_bp)
    app.register_blueprint(resource_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(allocation_bp)
    app.register_blueprint(dashboard_bp)

    @app.route("/api/health")
    def health():
        return {"status": "ok"}

    return app