def test_admin_route_rejects_missing_token(client):
    assert client.get("/api/admin/models").status_code == 401


def test_admin_route_rejects_wrong_token(client):
    response = client.get("/api/admin/models", headers={"Authorization": "Bearer wrong-token"})
    assert response.status_code == 401


def test_admin_route_accepts_valid_token(client, auth_headers):
    response = client.get("/api/admin/models", headers=auth_headers)
    assert response.status_code == 200


def test_public_routes_need_no_token(client):
    response = client.get("/api/products/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
