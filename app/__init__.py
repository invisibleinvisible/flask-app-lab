
import os

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from flask_bcrypt import Bcrypt
from flask_login import LoginManager

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

from .config import config


# Naming convention для обмежень і індексів
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


# Базовий клас моделей SQLAlchemy 2.0
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=convention)


# Ініціалізація розширень
db = SQLAlchemy(model_class=Base)
migrate = Migrate()
csrf = CSRFProtect()
bcrypt = Bcrypt()

login_manager = LoginManager()
login_manager.login_view = "users.login"
login_manager.login_message = "Спочатку увійдіть у систему."
login_manager.login_message_category = "warning"


def create_app(config_name=None):
    app = Flask(__name__)

    config_name = config_name or os.environ.get(
        "FLASK_CONFIG",
        "development"
    )

    app.config.from_object(
        config.get(config_name, config["development"])
    )

    app.config["SQLALCHEMY_ECHO"] = True

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)

    from .users import user_bp
    from .products import products_bp
    from .posts import posts_bp

    app.register_blueprint(user_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(posts_bp)

    from .views import main_bp
    app.register_blueprint(main_bp)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    return app
