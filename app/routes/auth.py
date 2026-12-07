from urllib.parse import urlparse

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from ..extensions import db
from ..models import User
from ..utils import EMAIL_RE, PHONE_RE, clean

bp = Blueprint("auth", __name__, url_prefix="/auth")


def _safe_next(target):
    if target and urlparse(target).netloc == "" and target.startswith("/"):
        return target
    return None


@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("main.index"))
    form = {}
    if request.method == "POST":
        form = {k: clean(request.form.get(k), 120) for k in
                ("full_name", "email", "student_id", "university", "phone")}
        form["email"] = form["email"].lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        errors = []
        if len(form["full_name"]) < 3:
            errors.append("Full name must be at least 3 characters.")
        if not EMAIL_RE.match(form["email"]):
            errors.append("Please enter a valid email address.")
        elif User.query.filter_by(email=form["email"]).first():
            errors.append("An account with this email already exists.")
        if not form["student_id"]:
            errors.append("Student ID is required.")
        elif User.query.filter_by(student_id=form["student_id"]).first():
            errors.append("This student ID is already registered.")
        if not form["university"]:
            errors.append("University is required.")
        if form["phone"] and not PHONE_RE.match(form["phone"]):
            errors.append("Please enter a valid phone number.")
        if len(password) < 8 or password.isalpha() or password.isdigit():
            errors.append("Password must be at least 8 characters and contain letters and numbers.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if errors:
            for e in errors:
                flash(e, "danger")
        else:
            user = User(role="student", **form)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            session.clear()
            session["user_id"] = user.id
            session.permanent = True
            flash(f"Welcome to UniMarket, {user.full_name.split()[0]}! Your account is ready.", "success")
            return redirect(url_for("dashboard.index"))
    return render_template("auth/register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("main.index"))
    email = ""
    if request.method == "POST":
        email = clean(request.form.get("email"), 120).lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user is None or not user.check_password(password):
            flash("Invalid email or password.", "danger")
        elif not user.is_active:
            flash("This account has been deactivated. Please contact the administrator.", "danger")
        else:
            session.clear()
            session["user_id"] = user.id
            session.permanent = bool(request.form.get("remember"))
            flash(f"Welcome back, {user.full_name.split()[0]}!", "success")
            default = url_for("admin.index") if user.is_admin else url_for("main.index")
            return redirect(_safe_next(request.args.get("next")) or default)
    return render_template("auth/login.html", email=email)


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
