from app.services.payment_service import is_stale_status


def test_success_cannot_be_regressed():
    assert is_stale_status("succeeded", "failed")
    assert is_stale_status("succeeded", "canceled")
