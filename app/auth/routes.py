from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_user, logout_user
from app.extensions import db
from app.models import User
from app.settings.services import get_active_company

bp = Blueprint("auth", __name__, url_prefix="/auth")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated: return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        identity = request.form.get("identity", "").strip()
        user = User.query.filter((User.username == identity) | (User.email == identity)).first()
        if user and user.check_password(request.form.get("password", "")) and user.is_active:
            login_user(user, remember=bool(request.form.get("remember")))
            return redirect(request.args.get("next") or url_for("dashboard.index"))
        flash("Incorrect username/email or password.", "error")
    return render_template("auth/login.html", company=get_active_company())

@bp.post("/logout")
def logout():
    session.pop("settings_unlocked_user_id", None)
    logout_user(); flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))
