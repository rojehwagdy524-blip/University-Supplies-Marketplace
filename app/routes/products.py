import math

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template,
                   request, url_for)

from ..extensions import db
from ..models import CONDITIONS, CartItem, Category, Product
from ..utils import clean, delete_image, login_required, parse_float, parse_int, save_image

bp = Blueprint("products", __name__, url_prefix="/products")

SORTS = {
    "newest": Product.created_at.desc(),
    "price_asc": Product.price.asc(),
    "price_desc": Product.price.desc(),
}


@bp.route("/")
def list_products():
    q = clean(request.args.get("q"), 100)
    category_slug = request.args.get("category", "")
    condition = request.args.get("condition", "")
    min_price = parse_float(request.args.get("min_price"))
    max_price = parse_float(request.args.get("max_price"))
    sort = request.args.get("sort", "newest")
    page = parse_int(request.args.get("page"), 1, 10_000) or 1

    query = Product.query.filter_by(is_active=True)
    category = None
    if category_slug:
        category = Category.query.filter_by(slug=category_slug).first()
        if category:
            query = query.filter_by(category_id=category.id)
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    if condition in CONDITIONS:
        query = query.filter_by(condition=condition)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    total = query.count()
    per_page = current_app.config["PRODUCTS_PER_PAGE"]
    pages = max(1, math.ceil(total / per_page))
    page = min(page, pages)
    products = (query.order_by(SORTS.get(sort, SORTS["newest"]))
                .offset((page - 1) * per_page).limit(per_page).all())

    args = {k: v for k, v in request.args.items() if k != "page"}
    return render_template("products/list.html", products=products, total=total, page=page,
                           pages=pages, q=q, category=category, condition=condition,
                           min_price=request.args.get("min_price", ""),
                           max_price=request.args.get("max_price", ""), sort=sort,
                           conditions=CONDITIONS, args=args)


@bp.route("/<int:product_id>")
def detail(product_id):
    product = db.get_or_404(Product, product_id)
    if not product.is_active and not (g.user and (g.user.is_admin or g.user.id == product.seller_id)):
        abort(404)
    related = (Product.query.filter_by(category_id=product.category_id, is_active=True)
               .filter(Product.id != product.id).filter(Product.quantity > 0)
               .order_by(Product.created_at.desc()).limit(4).all())
    return render_template("products/detail.html", product=product, related=related)


def _form_data():
    data = {
        "name": clean(request.form.get("name"), 120),
        "description": clean(request.form.get("description"), 3000),
        "price": parse_float(request.form.get("price"), 1, 500_000),
        "quantity": parse_int(request.form.get("quantity"), 1, 100),
        "condition": request.form.get("condition", ""),
        "category_id": parse_int(request.form.get("category_id"), 1, 10**9),
    }
    errors = []
    if len(data["name"]) < 3:
        errors.append("Product name must be at least 3 characters.")
    if len(data["description"]) < 10:
        errors.append("Description must be at least 10 characters.")
    if data["price"] is None:
        errors.append("Price must be a number between 1 and 500,000.")
    if data["quantity"] is None:
        errors.append("Quantity must be a whole number between 1 and 100.")
    if data["condition"] not in CONDITIONS:
        errors.append("Please choose a valid condition.")
    if not data["category_id"] or db.session.get(Category, data["category_id"]) is None:
        errors.append("Please choose a valid category.")
    return data, errors


@bp.route("/sell", methods=["GET", "POST"])
@login_required
def create():
    categories = Category.query.order_by(Category.name).all()
    form = {}
    if request.method == "POST":
        form, errors = _form_data()
        image, img_error = save_image(request.files.get("image"))
        if img_error:
            errors.append(img_error)
        if errors:
            delete_image(image)
            for e in errors:
                flash(e, "danger")
        else:
            product = Product(seller_id=g.user.id, image=image, **form)
            db.session.add(product)
            db.session.commit()
            flash("Your item is now listed on the marketplace!", "success")
            return redirect(url_for("products.detail", product_id=product.id))
    return render_template("products/form.html", product=None, form=form,
                           categories=categories, conditions=CONDITIONS)


def _own_product_or_403(product_id):
    product = db.get_or_404(Product, product_id)
    if product.seller_id != g.user.id and not g.user.is_admin:
        abort(403)
    if not product.is_active:
        abort(404)
    return product


@bp.route("/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
def edit(product_id):
    product = _own_product_or_403(product_id)
    categories = Category.query.order_by(Category.name).all()
    form = {}
    if request.method == "POST":
        form, errors = _form_data()
        image, img_error = save_image(request.files.get("image"))
        if img_error:
            errors.append(img_error)
        if errors:
            delete_image(image)
            for e in errors:
                flash(e, "danger")
        else:
            for key, value in form.items():
                setattr(product, key, value)
            if image:
                delete_image(product.image)
                product.image = image
            db.session.commit()
            flash("Listing updated.", "success")
            return redirect(url_for("products.detail", product_id=product.id))
    return render_template("products/form.html", product=product, form=form,
                           categories=categories, conditions=CONDITIONS)


@bp.route("/<int:product_id>/delete", methods=["POST"])
@login_required
def delete(product_id):
    product = _own_product_or_403(product_id)
    # Soft delete keeps order history intact; also remove it from every cart.
    product.is_active = False
    for item in CartItem.query.filter_by(product_id=product.id).all():
        db.session.delete(item)
    db.session.commit()
    flash(f'"{product.name}" was removed from the marketplace.', "info")
    return redirect(url_for("dashboard.index", tab="listings"))
