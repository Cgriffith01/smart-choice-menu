"""Smart Choice Menu Flask app."""

import os

from dotenv import load_dotenv
from flask import Flask

from app.services.fatsecret import FatSecretClient


def create_app(client=None):
    """Build the app. Tests pass in a fake client so no real API calls are made."""
    load_dotenv()
    app = Flask(__name__)

    if client is None:
        client = FatSecretClient(
            os.getenv("FATSECRET_CLIENT_ID"),
            os.getenv("FATSECRET_CLIENT_SECRET"),
        )
    app.config["FATSECRET_CLIENT"] = client

    from app.routes.main import bp
    app.register_blueprint(bp)

    return app
