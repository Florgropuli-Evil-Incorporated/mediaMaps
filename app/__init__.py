import os

from dotenv import load_dotenv
from flask import Flask
from .backend.db import close_db 


env_path = os.path.join(os.path.dirname(__file__), "passwords.env")
load_dotenv(env_path)


def create_app():
    app = Flask(
        __name__,
        template_folder="frontend/templates",
        static_folder="frontend/static",
    )
    app.secret_key = os.environ["SECRET_KEY"]
    app.teardown_appcontext(close_db)

    from .backend.routes import routes  # backend file for page routing

    app.register_blueprint(routes, url_prefix="/")

    return app
