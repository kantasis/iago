from flask import render_template
from flask_login import current_user, login_required

from app.blueprints.main import main_bp
from app.models.payment import Payment


@main_bp.route("/")
def home():
    return render_template("main/home.html")


@main_bp.route("/account")
@login_required
def account():
    payments = Payment.query.filter_by(user_id=current_user.id).order_by(Payment.created_at.desc()).all()
    return render_template("main/account.html", payments=payments)
