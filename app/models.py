"""Database models (SQLAlchemy ORM).

Tables: users, categories, products, carts, cart_items, orders, order_items
"""
from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db

def utcnow():
    """Current UTC time (naive, as stored by SQLite)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


ORDER_STATUSES = ["Pending", "Confirmed", "Completed", "Cancelled"]
CONDITIONS = ["New", "Like New", "Good", "Fair"]
PAYMENT_METHODS = ["Cash on Delivery", "Campus Meet-up (Pay in Person)"]


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    student_id = db.Column(db.String(30), unique=True)
    university = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    role = db.Column(db.String(10), nullable=False, default="student")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (db.CheckConstraint("role IN ('student', 'admin')", name="ck_user_role"),)

    products = db.relationship("Product", back_populates="seller", lazy=True)
    orders = db.relationship("Order", back_populates="buyer", lazy=True)
    cart = db.relationship("Cart", back_populates="user", uselist=False, lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == "admin"

    @property
    def initials(self):
        parts = (self.full_name or "?").split()
        return "".join(p[0] for p in parts[:2]).upper()


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)
    slug = db.Column(db.String(60), unique=True, nullable=False)
    icon = db.Column(db.String(40), nullable=False, default="fa-tag")
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    products = db.relationship("Product", back_populates="category", lazy=True)

    @property
    def active_product_count(self):
        return Product.query.filter_by(category_id=self.id, is_active=True).count()


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    condition = db.Column(db.String(20), nullable=False, default="Good")
    quantity = db.Column(db.Integer, nullable=False, default=1)
    image = db.Column(db.String(255))
    is_featured = db.Column(db.Boolean, nullable=False, default=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)  # False = removed listing
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (
        db.CheckConstraint("price >= 0", name="ck_product_price"),
        db.CheckConstraint("quantity >= 0", name="ck_product_quantity"),
    )

    seller = db.relationship("User", back_populates="products")
    category = db.relationship("Category", back_populates="products")
    cart_items = db.relationship("CartItem", back_populates="product", lazy=True)
    order_items = db.relationship("OrderItem", back_populates="product", lazy=True)

    @property
    def image_url(self):
        return f"uploads/{self.image}" if self.image else "img/placeholder.png"

    @property
    def in_stock(self):
        return self.is_active and self.quantity > 0


class Cart(db.Model):
    __tablename__ = "carts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="cart")
    items = db.relationship("CartItem", back_populates="cart", lazy=True, cascade="all, delete-orphan")

    @property
    def total(self):
        return round(sum(i.subtotal for i in self.items), 2)

    @property
    def count(self):
        return sum(i.quantity for i in self.items)


class CartItem(db.Model):
    __tablename__ = "cart_items"

    id = db.Column(db.Integer, primary_key=True)
    cart_id = db.Column(db.Integer, db.ForeignKey("carts.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    added_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    __table_args__ = (
        db.UniqueConstraint("cart_id", "product_id", name="uq_cart_product"),
        db.CheckConstraint("quantity > 0", name="ck_cart_item_quantity"),
    )

    cart = db.relationship("Cart", back_populates="items")
    product = db.relationship("Product", back_populates="cart_items")

    @property
    def subtotal(self):
        return round(self.product.price * self.quantity, 2)


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(60), nullable=False)
    notes = db.Column(db.String(500))
    payment_method = db.Column(db.String(40), nullable=False, default="Cash on Delivery")
    total_amount = db.Column(db.Float, nullable=False, default=0)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    __table_args__ = (
        db.CheckConstraint("status IN ('Pending', 'Confirmed', 'Completed', 'Cancelled')", name="ck_order_status"),
        db.CheckConstraint("total_amount >= 0", name="ck_order_total"),
    )

    buyer = db.relationship("User", back_populates="orders")
    items = db.relationship("OrderItem", back_populates="order", lazy=True, cascade="all, delete-orphan")

    @property
    def number(self):
        return f"USM-{self.id:05d}"

    @property
    def status_color(self):
        return {"Pending": "warning", "Confirmed": "info", "Completed": "success", "Cancelled": "secondary"}.get(self.status, "light")

    @property
    def status_step(self):
        return {"Pending": 1, "Confirmed": 2, "Completed": 3}.get(self.status, 0)


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    product_name = db.Column(db.String(120), nullable=False)  # snapshot at time of purchase
    unit_price = db.Column(db.Float, nullable=False)          # snapshot at time of purchase
    quantity = db.Column(db.Integer, nullable=False, default=1)

    __table_args__ = (db.CheckConstraint("quantity > 0", name="ck_order_item_quantity"),)

    order = db.relationship("Order", back_populates="items")
    product = db.relationship("Product", back_populates="order_items")

    @property
    def subtotal(self):
        return round(self.unit_price * self.quantity, 2)
