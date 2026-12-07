"""University Supplies Marketplace - Flask application factory."""
import os

from flask import Flask, g, render_template

from config import Config
from .extensions import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    db_path = app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///", "")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    db.init_app(app)

    from . import models  # noqa: F401  (register models)
    from .models import Category
    from .utils import check_csrf, csrf_token, load_logged_in_user

    @app.before_request
    def before_request():
        load_logged_in_user()
        check_csrf()

    @app.context_processor
    def inject_globals():
        cart_count = 0
        if g.get("user") is not None and g.user.cart is not None:
            cart_count = g.user.cart.count
        return {
            "current_user": g.get("user"),
            "csrf_token": csrf_token,
            "cart_count": cart_count,
            "nav_categories": Category.query.order_by(Category.name).all(),
            "currency": app.config["CURRENCY"],
        }

    @app.template_filter("money")
    def money(value):
        return f"{value:,.2f}"

    @app.template_filter("date")
    def date(value, fmt="%d %b %Y"):
        return value.strftime(fmt) if value else ""

    from .routes import admin, auth, cart, dashboard, main, orders, products
    for module in (main, auth, products, cart, orders, dashboard, admin):
        app.register_blueprint(module.bp)

    def error_page(code, title, message):
        return render_template("error.html", code=code, title=title, message=message), code

    app.register_error_handler(400, lambda e: error_page(400, "Bad request", getattr(e, "description", "")))
    app.register_error_handler(403, lambda e: error_page(403, "Access denied", "You don't have permission to view this page."))
    app.register_error_handler(404, lambda e: error_page(404, "Page not found", "The page you're looking for doesn't exist or was removed."))
    app.register_error_handler(413, lambda e: error_page(413, "File too large", "Images must be smaller than 3 MB."))

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return error_page(500, "Something went wrong", "An unexpected error occurred. Please try again.")

    with app.app_context():
        db.create_all()

    return app
