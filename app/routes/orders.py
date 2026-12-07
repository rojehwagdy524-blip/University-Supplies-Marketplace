from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..extensions import db
from ..models import PAYMENT_METHODS, CartItem, Order, OrderItem
from ..utils import PHONE_RE, clean, get_or_create_cart, login_required

bp = Blueprint("orders", __name__)


@bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart = get_or_create_cart(g.user)
    items = list(cart.items)
    if not items:
        flash("Your cart is empty.", "info")
        return redirect(url_for("products.list_products"))

    form = {"full_name": g.user.full_name, "phone": g.user.phone or "", "address": "",
            "city": "", "notes": "", "payment_method": PAYMENT_METHODS[0]}
    if request.method == "POST":
        form = {
            "full_name": clean(request.form.get("full_name"), 100),
            "phone": clean(request.form.get("phone"), 20),
            "address": clean(request.form.get("address"), 255),
            "city": clean(request.form.get("city"), 60),
            "notes": clean(request.form.get("notes"), 500),
            "payment_method": request.form.get("payment_method", ""),
        }
        errors = []
        if len(form["full_name"]) < 3:
            errors.append("Please enter the recipient's full name.")
        if not PHONE_RE.match(form["phone"]):
            errors.append("Please enter a valid phone number.")
        if len(form["address"]) < 5:
            errors.append("Please enter a delivery address or campus meeting point.")
        if len(form["city"]) < 2:
            errors.append("Please enter your city.")
        if form["payment_method"] not in PAYMENT_METHODS:
            errors.append("Please choose a payment method.")
        for item in items:
            p = item.product
            if not p.in_stock:
                errors.append(f'"{p.name}" is no longer available - please remove it from your cart.')
            elif item.quantity > p.quantity:
                errors.append(f'Only {p.quantity} of "{p.name}" left - please update your cart.')
            elif p.seller_id == g.user.id:
                errors.append(f'You can\'t buy your own listing "{p.name}".')
        if errors:
            for e in errors:
                flash(e, "danger")
        else:
            order = Order(buyer_id=g.user.id, status="Pending",
                          total_amount=cart.total, **form)
            db.session.add(order)
            db.session.flush()  # get order.id
            for item in items:
                p = item.product
                db.session.add(OrderItem(order_id=order.id, product_id=p.id, product_name=p.name,
                                         unit_price=p.price, quantity=item.quantity))
                p.quantity -= item.quantity
                db.session.delete(item)
            if not g.user.phone:
                g.user.phone = form["phone"]
            db.session.commit()
            return redirect(url_for("orders.confirmation", order_id=order.id))
    return render_template("checkout.html", cart=cart, form=form, payment_methods=PAYMENT_METHODS)


def _visible_order(order_id):
    order = db.get_or_404(Order, order_id)
    if order.buyer_id != g.user.id and not g.user.is_admin:
        abort(403)
    return order


@bp.route("/orders/<int:order_id>/confirmation")
@login_required
def confirmation(order_id):
    return render_template("orders/confirmation.html", order=_visible_order(order_id))


@bp.route("/orders/<int:order_id>")
@login_required
def detail(order_id):
    return render_template("orders/detail.html", order=_visible_order(order_id))


def restore_stock(order):
    for item in order.items:
        if item.product is not None:
            item.product.quantity += item.quantity


@bp.route("/orders/<int:order_id>/cancel", methods=["POST"])
@login_required
def cancel(order_id):
    order = db.get_or_404(Order, order_id)
    if order.buyer_id != g.user.id:
        abort(403)
    if order.status != "Pending":
        flash("Only pending orders can be cancelled.", "warning")
    else:
        order.status = "Cancelled"
        restore_stock(order)
        db.session.commit()
        flash(f"Order {order.number} was cancelled.", "info")
    return redirect(url_for("orders.detail", order_id=order.id))
