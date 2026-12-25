def test_checkout_requires_authentication(client):
    response = client.post("/stripe/checkout")
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]
