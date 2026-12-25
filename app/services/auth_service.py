from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models.user import User


def normalize_email(email):
    if email is None:
        return ""
    return email.strip().lower()


def create_user(email, password):
    normalized = normalize_email(email)
    if "@" not in normalized or len(normalized) > 320:
        return None
    if len(password) < 8:
        return None
    if db.session.query(User).filter_by(email=normalized).first():
        return None

    user = User(email=normalized, password_hash=generate_password_hash(password))
    db.session.add(user)
    db.session.commit()
    return user


def verify_credentials(email, password):
    normalized = normalize_email(email)
    user = db.session.query(User).filter_by(email=normalized).first()
    if user is None:
        return None
    if not check_password_hash(user.password_hash, password):
        return None
    return user
