def test_payment_table_can_be_created(app):
    from app.models.payment import Payment

    with app.app_context():
        assert Payment.__tablename__ == "payments"
