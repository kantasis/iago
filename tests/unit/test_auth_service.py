from app.services.auth_service import normalize_email, verify_credentials


def test_normalize_email():
    assert normalize_email("  User@Example.COM ") == "user@example.com"


def test_verify_credentials_rejects_unknown_user(app):
    with app.app_context():
        assert verify_credentials("missing@example.com", "password") is None
