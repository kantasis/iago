def test_public_layout(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert '<nav class="navbar' in html
    assert "<footer" in html
    assert "viewport" in html
