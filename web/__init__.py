import os
import secrets

from flask import Flask


def criar_app() -> Flask:
    """Cria a aplicação Flask e registra as rotas do SGEA."""
    app = Flask(__name__)
    app.secret_key = os.environ.get("SGEA_SECRET_KEY") or secrets.token_hex(32)

    from .routes import web_bp
    app.register_blueprint(web_bp)

    return app
