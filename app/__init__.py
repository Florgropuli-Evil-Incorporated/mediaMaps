import os

from dotenv import load_dotenv
from flask import Flask
from .backend.db import close_db 
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect


env_path = os.path.join(os.path.dirname(__file__), "passwords.env")
load_dotenv(env_path)

login_manager = LoginManager()  #keeps track of who is logged in
csrf = CSRFProtect()  #forms from other sites protection



def create_app():
    app = Flask(
        __name__,
        template_folder="frontend/templates",
        static_folder="frontend/static",
    )
    app.secret_key = os.environ["SECRET_KEY"]
    from .backend.db import close_db
    app.teardown_appcontext(close_db)

    csrf.init_app(app)

    #login stuff
    from .backend.auth import auth, load_user
    login_manager.init_app(app)
    login_manager.user_loader(load_user)
    login_manager.login_view = "auth.login"  # where logged out users get sent
    login_manager.login_message = "Log in to see that page."


    from .backend.routes import routes  # backend file for page routing

    app.register_blueprint(routes, url_prefix="/")
    app.register_blueprint(auth)
    from .backend.social import social
    app.register_blueprint(social)

    return app
