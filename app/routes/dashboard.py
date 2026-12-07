from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..extensions import db
from ..models import Order, OrderItem, Product
from ..utils import PHONE_RE, clean, login_required

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@bp.route("/")
@login_required
def index():
    tab = request.args.get("tab", "overview")
    listings = (Product.query.filter_by(seller_id=g.user.id, is_active=True)
                .order_by(Product.created_at.desc()).all())
    orders = Order.query.filter_by(buyer_id=g.user.id).order_by(Order.created_at.desc()).all()
    purchased = [(o, i) for o in orders if o.status != "Cancelled" for i in o.items]
    my_ids = [p.id for p in Product.query.filter_by(seller_id=g.user.id).all()]
    sales = []
    if my_ids:
        sales = [i for i in OrderItem.query.filter(OrderItem.product_id.in_(my_ids)).all()
                 if i.order.status != "Cancelled"]
        sales.sort(key=lambda i: i.order.created_at, reverse=True)
    stats = {
        "listings": len(listings),
        "orders": len(orders),
        "spent": sum(o.total_amount for o in orders if o.status != "Cancelled"),
        "earned": sum(i.subtotal for i in sales if i.order.status == "Completed"),
    }
    return render_template("dashboard/index.html", tab=tab, listings=listings, orders=orders,
                           purchased=purchased, sales=sales, stats=stats)


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = g.user
    if request.method == "POST":
        action = request.form.get("action")
        if action == "password":
            current = request.form.get("current_password", "")
            new = request.form.get("new_password", "")
            if not user.check_password(current):
                flash("Current password is incorrect.", "danger")
            elif len(new) < 8 or new.isalpha() or new.isdigit():
                flash("New password must be at least 8 characters and contain letters and numbers.", "danger")
            elif new != request.form.get("confirm_password"):
                flash("New passwords do not match.", "danger")
            else:
                user.set_password(new)
                db.session.commit()
                flash("Password changed successfully.", "success")
                return redirect(url_for("dashboard.profile"))
        else:
            full_name = clean(request.form.get("full_name"), 100)
            university = clean(request.form.get("university"), 120)
            phone = clean(request.form.get("phone"), 20)
            if len(full_name) < 3:
                flash("Full name must be at least 3 characters.", "danger")
            elif phone and not PHONE_RE.match(phone):
                flash("Please enter a valid phone number.", "danger")
            else:
                user.full_name, user.university, user.phone = full_name, university, phone
                db.session.commit()
                flash("Profile updated.", "success")
                return redirect(url_for("dashboard.index"))
    return render_template("dashboard/profile.html", user=user)
