from flask import Blueprint, render_template

from ..models import Category, Product, User

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    featured = (Product.query.filter_by(is_active=True, is_featured=True)
                .filter(Product.quantity > 0)
                .order_by(Product.created_at.desc()).limit(8).all())
    recent = (Product.query.filter_by(is_active=True)
              .filter(Product.quantity > 0)
              .order_by(Product.created_at.desc()).limit(8).all())
    categories = Category.query.order_by(Category.name).all()
    stats = {
        "products": Product.query.filter_by(is_active=True).count(),
        "students": User.query.filter_by(role="student", is_active=True).count(),
        "categories": len(categories),
    }
    return render_template("index.html", featured=featured, recent=recent,
                           categories=categories, stats=stats)
