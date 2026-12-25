def test_user_table_can_be_created(app):
    from app.models.user import User

    with app.app_context():
        assert User.__tablename__ == "users"
