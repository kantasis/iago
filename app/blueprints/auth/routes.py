from flask import flash, redirect, render_template, request, url_for
from flask_login import login_required, login_user, logout_user

from app.blueprints.auth import auth_bp
from app.blueprints.auth.forms import validate_registration
from app.services.auth_service import create_user, verify_credentials


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        _, error = validate_registration(request.form.get("email"), request.form.get("password", ""))
        if error:
            flash(error)
            return render_template("auth/register.html"), 400

        user = create_user(request.form.get("email"), request.form.get("password"))
        if user is None:
            flash("Registration could not be completed.")
            return render_template("auth/register.html"), 400
        flash("Account created. Sign in to continue.")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = verify_credentials(request.form.get("email"), request.form.get("password", ""))
        if user is None:
            flash("Invalid email or password.")
            return render_template("auth/login.html"), 401
        login_user(user)
        return redirect(url_for("main.account"))

    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.home"))
