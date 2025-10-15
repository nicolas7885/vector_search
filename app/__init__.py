from flask import Flask


def create_app() -> Flask:
    app = Flask(__name__)

    # Register routes
    from .routes import bp as main_bp
    app.register_blueprint(main_bp)

    return app


