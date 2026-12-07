from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..extensions import db
from ..models import CartItem, Product
from ..utils import get_or_create_cart, login_required, parse_int

bp = Blueprint("cart", __name__, url_prefix="/cart")


@bp.route("/")
@login_required
def view():
    cart = get_or_create_cart(g.user)
    return render_template("cart.html", cart=cart)


@bp.route("/add/<int:product_id>", methods=["POST"])
@login_required
def add(product_id):
    product = db.get_or_404(Product, product_id)
    quantity = parse_int(request.form.get("quantity", 1), 1, 100) or 1
    back = request.referrer or url_for("products.detail", product_id=product.id)
    if not product.in_stock:
        flash("Sorry, this item is no longer available.", "warning")
        return redirect(back)
    if product.seller_id == g.user.id:
        flash("You can't buy your own listing.", "warning")
        return redirect(back)

    cart = get_or_create_cart(g.user)
    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product.id).first()
    new_qty = (item.quantity if item else 0) + quantity
    if new_qty > product.quantity:
        new_qty = product.quantity
        flash(f"Only {product.quantity} available - quantity adjusted.", "info")
    if item:
        item.quantity = new_qty
    else:
        db.session.add(CartItem(cart_id=cart.id, product_id=product.id, quantity=new_qty))
    db.session.commit()
    flash(f'Added "{product.name}" to your cart.', "success")
    if request.form.get("buy_now"):
        return redirect(url_for("cart.view"))
    return redirect(back)


def _own_item(item_id):
    item = db.get_or_404(CartItem, item_id)
    cart = get_or_create_cart(g.user)
    if item.cart_id != cart.id:
        from flask import abort
        abort(403)
    return item


@bp.route("/update/<int:item_id>", methods=["POST"])
@login_required
def update(item_id):
    item = _own_item(item_id)
    quantity = parse_int(request.form.get("quantity"), 1, 100)
    if quantity is None:
        flash("Quantity must be between 1 and 100.", "danger")
    else:
        if quantity > item.product.quantity:
            quantity = item.product.quantity
            flash(f"Only {quantity} available - quantity adjusted.", "info")
        item.quantity = quantity
        db.session.commit()
    return redirect(url_for("cart.view"))


@bp.route("/remove/<int:item_id>", methods=["POST"])
@login_required
def remove(item_id):
    item = _own_item(item_id)
    db.session.delete(item)
    db.session.commit()
    flash("Item removed from your cart.", "info")
    return redirect(url_for("cart.view"))
