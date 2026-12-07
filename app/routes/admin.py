from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..extensions import db
from ..models import ORDER_STATUSES, CartItem, Category, Order, Product, User
from ..utils import admin_required, clean, slugify
from .orders import restore_stock

bp = Blueprint("admin", __name__, url_prefix="/admin")

ALLOWED_TRANSITIONS = {
    "Pending": ["Confirmed", "Cancelled"],
    "Confirmed": ["Completed", "Cancelled"],
    "Completed": [],
    "Cancelled": [],
}


@bp.route("/")
@admin_required
def index():
    orders = Order.query.all()
    stats = {
        "students": User.query.filter_by(role="student").count(),
        "products": Product.query.filter_by(is_active=True).count(),
        "orders": len(orders),
        "revenue": sum(o.total_amount for o in orders if o.status == "Completed"),
        "pending": sum(1 for o in orders if o.status == "Pending"),
        "categories": Category.query.count(),
    }
    by_status = {s: sum(1 for o in orders if o.status == s) for s in ORDER_STATUSES}
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(6).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template("admin/index.html", stats=stats, by_status=by_status,
                           recent_orders=recent_orders, recent_users=recent_users)

# ---------------------------------------------------------------- users ---

@bp.route("/users")
@admin_required
def users():
    q = clean(request.args.get("q"), 100)
    query = User.query
    if q:
        query = query.filter(db.or_(User.full_name.ilike(f"%{q}%"), User.email.ilike(f"%{q}%")))
    return render_template("admin/users.html", users=query.order_by(User.created_at.desc()).all(), q=q)


@bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@admin_required
def toggle_user(user_id):
    user = db.get_or_404(User, user_id)
    if user.id == g.user.id:
        flash("You can't deactivate your own account.", "warning")
    else:
        user.is_active = not user.is_active
        db.session.commit()
        flash(f"{user.full_name} is now {'active' if user.is_active else 'deactivated'}.", "success")
    return redirect(url_for("admin.users"))


@bp.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def change_role(user_id):
    user = db.get_or_404(User, user_id)
    role = request.form.get("role")
    if role not in ("student", "admin"):
        abort(400)
    if user.id == g.user.id:
        flash("You can't change your own role.", "warning")
    else:
        user.role = role
        db.session.commit()
        flash(f"{user.full_name} is now {'an admin' if role == 'admin' else 'a student'}.", "success")
    return redirect(url_for("admin.users"))

# ------------------------------------------------------------- products ---

@bp.route("/products")
@admin_required
def products():
    q = clean(request.args.get("q"), 100)
    status = request.args.get("status", "active")
    query = Product.query
    if status == "active":
        query = query.filter_by(is_active=True)
    elif status == "removed":
        query = query.filter_by(is_active=False)
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    return render_template("admin/products.html", products=query.order_by(Product.created_at.desc()).all(),
                           q=q, status=status)


@bp.route("/products/<int:product_id>/feature", methods=["POST"])
@admin_required
def feature_product(product_id):
    product = db.get_or_404(Product, product_id)
    product.is_featured = not product.is_featured
    db.session.commit()
    flash(f'"{product.name}" {"is now featured" if product.is_featured else "is no longer featured"}.', "success")
    return redirect(request.referrer or url_for("admin.products"))


@bp.route("/products/<int:product_id>/remove", methods=["POST"])
@admin_required
def remove_product(product_id):
    product = db.get_or_404(Product, product_id)
    product.is_active = not product.is_active
    if not product.is_active:
        product.is_featured = False
        for item in CartItem.query.filter_by(product_id=product.id).all():
            db.session.delete(item)
    db.session.commit()
    flash(f'"{product.name}" was {"restored" if product.is_active else "removed from the marketplace"}.', "success")
    return redirect(request.referrer or url_for("admin.products"))

# ----------------------------------------------------------- categories ---

@bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    if request.method == "POST":
        cat_id = request.form.get("category_id")
        name = clean(request.form.get("name"), 60)
        icon = clean(request.form.get("icon"), 40) or "fa-tag"
        description = clean(request.form.get("description"), 255)
        slug = slugify(name)
        existing = Category.query.filter_by(slug=slug).first()
        if len(name) < 2:
            flash("Category name must be at least 2 characters.", "danger")
        elif not icon.startswith("fa-"):
            flash("Icon must be a Font Awesome class such as fa-book.", "danger")
        elif existing and str(existing.id) != str(cat_id):
            flash("A category with this name already exists.", "danger")
        else:
            if cat_id:
                category = db.get_or_404(Category, int(cat_id))
                category.name, category.slug, category.icon, category.description = name, slug, icon, description
                flash("Category updated.", "success")
            else:
                db.session.add(Category(name=name, slug=slug, icon=icon, description=description))
                flash("Category added.", "success")
            db.session.commit()
        return redirect(url_for("admin.categories"))
    return render_template("admin/categories.html", categories=Category.query.order_by(Category.name).all())


@bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@admin_required
def delete_category(category_id):
    category = db.get_or_404(Category, category_id)
    if Product.query.filter_by(category_id=category.id).count():
        flash("This category still has products. Move or remove them first.", "warning")
    else:
        db.session.delete(category)
        db.session.commit()
        flash("Category deleted.", "success")
    return redirect(url_for("admin.categories"))

# --------------------------------------------------------------- orders ---

@bp.route("/orders")
@admin_required
def orders():
    status = request.args.get("status", "")
    query = Order.query
    if status in ORDER_STATUSES:
        query = query.filter_by(status=status)
    return render_template("admin/orders.html", orders=query.order_by(Order.created_at.desc()).all(),
                           status=status, statuses=ORDER_STATUSES, transitions=ALLOWED_TRANSITIONS)


@bp.route("/orders/<int:order_id>/status", methods=["POST"])
@admin_required
def update_order(order_id):
    order = db.get_or_404(Order, order_id)
    new_status = request.form.get("status")
    if new_status not in ALLOWED_TRANSITIONS.get(order.status, []):
        flash(f"An order that is {order.status} can't be changed to {new_status}.", "danger")
    else:
        if new_status == "Cancelled":
            restore_stock(order)
        order.status = new_status
        db.session.commit()
        flash(f"Order {order.number} is now {new_status}.", "success")
    return redirect(request.referrer or url_for("admin.orders"))
