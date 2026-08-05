from flask import Flask

from app.config import Config
from app.errors import register_error_handlers
from app.extensions import db, migrate
from app.routes import users_bp


def create_app(config_class: type[Config] = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(users_bp)
    register_error_handlers(app)

    @app.get("/health")
    def health():
        return {"status": "ok"}, 200

    if app.config["AUTO_CREATE_TABLES"]:
        with app.app_context():
            db.create_all()

    return app
