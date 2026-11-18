
import os

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

from .config import config


# Ініціалізація розширень
db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()


def create_app(config_name=None):
    app = Flask(__name__)

    # Вибір конфігурації
    config_name = config_name or os.environ.get(
        "FLASK_CONFIG", "development"
    )

    app.config.from_object(
        config.get(config_name, config["development"])
    )

    # Ініціалізація розширень
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # Реєстрація Blueprint
    from .users import user_bp
    from .products import products_bp
    from .posts import posts_bp

    app.register_blueprint(user_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(posts_bp)

    # Основні маршрути
    from .views import main_bp

    app.register_blueprint(main_bp)

    # Обробник помилки 404
    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    return app
