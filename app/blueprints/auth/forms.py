from app.services.auth_service import normalize_email


def validate_registration(email, password):
    normalized = normalize_email(email)
    if "@" not in normalized or len(normalized) > 320:
        return None, "Enter a valid email address."
    if len(password) < 8:
        return None, "Password must be at least 8 characters."
    return normalized, None
