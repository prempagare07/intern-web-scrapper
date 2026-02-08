"""
Flask application factory for the internship tracker dashboard.
"""

import os

from flask import Flask

from config import Config
from database.models import db


def create_app(config_class=Config):
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(__file__), "templates"),
        static_folder=os.path.join(os.path.dirname(__file__), "static"),
    )
    app.config.from_object(config_class)

    # Initialize database
    db.init_app(app)

    with app.app_context():
        db.create_all()

    # Register routes
    from dashboard.routes import main_bp
    app.register_blueprint(main_bp)

    return app
