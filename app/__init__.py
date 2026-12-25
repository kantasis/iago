import os

from flask import Flask

from app.config import Config
from app.extensions import csrf, db, migrate, login_manager


def create_app(test_config=None):
    app = Flask(__name__)

    if test_config is None:
        app.config.from_object(Config)
    else:
        app.config.from_mapping(test_config)

    required_settings = (
        "SECRET_KEY",
        "DATABASE_URL",
        "STRIPE_SECRET_KEY",
        "STRIPE_WEBHOOK_SECRET",
        "STRIPE_PRICE_ID",
    )
    for setting in required_settings:
        if not app.config.get(setting):
            raise RuntimeError(f"Missing required configuration: {setting}")

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    login_manager.init_app(app)

    from app.models import User
    login_manager.user_loader(lambda user_id: db.session.get(User, int(user_id)))

    from app.blueprints.main import main_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.stripe import stripe_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(stripe_bp, url_prefix="/stripe")

    return app
