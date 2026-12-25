import stripe
from flask import abort, current_app, redirect, render_template, request
from flask_login import login_required

from app.blueprints.stripe import stripe_bp
from app.services.payment_service import create_checkout, process_event


@stripe_bp.route("/checkout", methods=["POST"])
@login_required
def checkout():
    from flask_login import current_user

    try:
        session = create_checkout(current_app, current_user)
        return redirect(session.url)
    except Exception:
        return render_template("stripe/cancel.html", error="Checkout could not be started."), 503


@stripe_bp.route("/return/success")
def success():
    return render_template("stripe/success.html")


@stripe_bp.route("/return/cancel")
def cancel():
    return render_template("stripe/cancel.html")


@stripe_bp.route("/webhook", methods=["POST"])
def webhook():
    payload = request.get_data()
    signature = request.headers.get("Stripe-Signature")
    if not signature:
        abort(400)

    try:
        event = stripe.Webhook.construct_event(
            payload,
            signature,
            current_app.config["STRIPE_WEBHOOK_SECRET"],
        )
    except (ValueError, stripe.SignatureVerificationError):
        abort(400)

    try:
        process_event(current_app, event)
    except Exception:
        return "Retryable processing failure", 500
    return "OK", 200
