from tests._commerce_helpers import auth_header, create_user, register, seed_product


def _customer_token(client):
    token, _ = register(client, "cartuser@example.com")
    return token


def test_add_item_without_token_401_or_403(client):
    pid = seed_product(client)
    r = client.post("/api/cart/items", json={"product_id": str(pid), "quantity": 1})
    assert r.status_code in (401, 403)


def test_cart_crud_flow(client):
    token = _customer_token(client)
    pid = seed_product(client, stock=10, price=5)
    h = auth_header(token)

    add = client.post(
        "/api/cart/items", headers=h, json={"product_id": str(pid), "quantity": 2}
    )
    assert add.status_code == 201
    item_id = add.json()["id"]

    cart = client.get("/api/cart/", headers=h)
    assert cart.status_code == 200
    body = cart.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["quantity"] == 2
    assert float(body["total"]) == 10

    patched = client.patch(
        f"/api/cart/items/{item_id}", headers=h, json={"quantity": 3}
    )
    assert patched.status_code == 200
    assert float(patched.json()["total"]) == 15

    deleted = client.delete(f"/api/cart/items/{item_id}", headers=h)
    assert deleted.status_code == 200
    assert len(deleted.json()["items"]) == 0


def test_add_item_missing_product_404(client):
    import uuid

    token = _customer_token(client)
    r = client.post(
        "/api/cart/items",
        headers=auth_header(token),
        json={"product_id": str(uuid.uuid4()), "quantity": 1},
    )
    assert r.status_code == 404
