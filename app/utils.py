"""Shared helpers: authentication decorators, CSRF protection, validation, uploads."""
import os
import re
import secrets
import uuid
from functools import wraps

from flask import abort, current_app, flash, g, redirect, request, session, url_for
from werkzeug.utils import secure_filename

from .extensions import db
from .models import Cart, User

EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")
PHONE_RE = re.compile(r"^\+?[0-9 ()-]{7,20}$")

# ---------------------------------------------------------------- auth ----

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login", next=request.full_path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("auth.login", next=request.full_path))
        if not g.user.is_admin:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def load_logged_in_user():
    user_id = session.get("user_id")
    g.user = db.session.get(User, user_id) if user_id else None
    if g.user is not None and not g.user.is_active:
        session.clear()
        g.user = None


def get_or_create_cart(user):
    cart = Cart.query.filter_by(user_id=user.id).first()
    if cart is None:
        cart = Cart(user_id=user.id)
        db.session.add(cart)
        db.session.commit()
    return cart

# ---------------------------------------------------------------- csrf ----

def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def check_csrf():
    if request.method == "POST":
        token = request.form.get("csrf_token", "")
        if not token or not secrets.compare_digest(token, session.get("_csrf", "")):
            abort(400, description="Your form session expired. Please go back, refresh the page and try again.")

# ---------------------------------------------------------- validation ----

def clean(value, max_len=255):
    return (value or "").strip()[:max_len]


def parse_float(value, minimum=0.0, maximum=1_000_000.0):
    try:
        number = round(float(value), 2)
    except (TypeError, ValueError):
        return None
    return number if minimum <= number <= maximum else None


def parse_int(value, minimum=1, maximum=1000):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return None
    return number if minimum <= number <= maximum else None

# -------------------------------------------------------------- uploads ---

_SIGNATURES = {
    b"\x89PNG\r\n\x1a\n": "png",
    b"\xff\xd8\xff": "jpg",
    b"GIF87a": "gif",
    b"GIF89a": "gif",
}


def _looks_like_image(header: bytes) -> bool:
    if any(header.startswith(sig) for sig in _SIGNATURES):
        return True
    return header[:4] == b"RIFF" and header[8:12] == b"WEBP"


def save_image(file_storage):
    """Validate and save an uploaded image. Returns (filename, error)."""
    if not file_storage or not file_storage.filename:
        return None, None
    filename = secure_filename(file_storage.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]:
        return None, "Image must be PNG, JPG, GIF or WEBP."
    header = file_storage.stream.read(16)
    file_storage.stream.seek(0)
    if not _looks_like_image(header):
        return None, "The uploaded file is not a valid image."
    new_name = f"{uuid.uuid4().hex}.{ext}"
    file_storage.save(os.path.join(current_app.config["UPLOAD_FOLDER"], new_name))
    return new_name, None


def delete_image(filename):
    if not filename:
        return
    path = os.path.join(current_app.config["UPLOAD_FOLDER"], os.path.basename(filename))
    if os.path.isfile(path):
        os.remove(path)


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
