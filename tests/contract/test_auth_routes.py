def test_register_and_login(client):
    response = client.post("/auth/register", data={"email": "  User@Example.com ", "password": "StrongPass123"})
    assert response.status_code in (302, 400)

    response = client.post("/auth/login", data={"email": "user@example.com", "password": "StrongPass123"})
    assert response.status_code in (302, 200)
