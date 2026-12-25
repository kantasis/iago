from sqlalchemy.exc import IntegrityError
import stripe

from app.extensions import db
from app.models.payment import Payment
from app.models.stripe_event import StripeEvent


def is_stale_status(current_status, next_status):
    if current_status in ("succeeded", "canceled"):
        return True
    if current_status == "failed" and next_status == "pending":
        return True
    return False


def create_checkout(app, user):
    stripe.api_key = app.config["STRIPE_SECRET_KEY"]
    price = stripe.Price.retrieve(app.config["STRIPE_PRICE_ID"])
    amount_minor = int(price.unit_amount)
    currency = price.currency.lower()
    payment = Payment(
        user_id=user.id,
        amount_minor=amount_minor,
        currency=currency,
        status="pending",
    )
    db.session.add(payment)
    db.session.flush()

    session = stripe.checkout.Session.create(
        mode="payment",
        payment_method_types=["card"],
        line_items=[{"price": app.config["STRIPE_PRICE_ID"], "quantity": 1}],
        success_url=app.config.get("APP_BASE_URL", "http://localhost:8000") + "/stripe/return/success?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=app.config.get("APP_BASE_URL", "http://localhost:8000") + "/stripe/return/cancel",
        client_reference_id=str(user.id),
        metadata={"payment_id": str(payment.id)},
        idempotency_key=f"payment-{payment.id}",
    )
    payment.stripe_checkout_session_id = session.id
    db.session.commit()
    return session


def process_event(app, event):
    existing = db.session.query(StripeEvent).filter_by(stripe_event_id=event["id"]).first()
    if existing:
        return

    event_type = event["type"]
    stripe.api_key = app.config["STRIPE_SECRET_KEY"]
    data_object = event["data"]["object"]

    try:
        if event_type == "checkout.session.completed":
            session_id = data_object["id"]
            current = stripe.checkout.Session.retrieve(session_id)
            if current.payment_status != "paid":
                raise ValueError("Checkout session is not paid")
            payment = db.session.query(Payment).filter_by(stripe_checkout_session_id=session_id).first()
            if payment and payment.status != "succeeded":
                payment.status = "succeeded"
                payment.stripe_payment_intent_id = current.payment_intent

        elif event_type == "checkout.session.expired":
            session_id = data_object["id"]
            current = stripe.checkout.Session.retrieve(session_id)
            if current.status != "expired" or current.payment_status != "unpaid":
                raise ValueError("Checkout session is not verified expired and unpaid")
            payment = db.session.query(Payment).filter_by(stripe_checkout_session_id=session_id).first()
            if payment and not is_stale_status(payment.status, "canceled"):
                payment.status = "canceled"

        elif event_type == "payment_intent.payment_failed":
            intent_id = data_object["id"]
            payment = db.session.query(Payment).filter_by(stripe_payment_intent_id=intent_id).first()
            if payment is None:
                checkout_session_id = data_object.get("metadata", {}).get("checkout_session_id")
                if checkout_session_id:
                    payment = db.session.query(Payment).filter_by(stripe_checkout_session_id=checkout_session_id).first()
            if payment:
                current_session = stripe.checkout.Session.retrieve(payment.stripe_checkout_session_id)
                if current_session.status == "open" and not is_stale_status(payment.status, "failed"):
                    payment.status = "failed"
                    payment.stripe_payment_intent_id = intent_id

        db.session.add(StripeEvent(stripe_event_id=event["id"], event_type=event_type))
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
    except Exception:
        db.session.rollback()
        raise
