from tests._commerce_helpers import (
    auth_header,
    create_user,
    get_product_stock,
    register,
    seed_product,
)


def _seed_cart(client, token, pid, qty):
    r = client.post(
        "/api/cart/items",
        headers=auth_header(token),
        json={"product_id": str(pid), "quantity": qty},
    )
    assert r.status_code == 201, r.text


def test_checkout_happy_path(client):
    token, _ = register(client, "buyer@example.com")
    pid = seed_product(client, stock=5, price=10)
    _seed_cart(client, token, pid, 2)

    r = client.post("/api/orders/checkout", headers=auth_header(token))
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["status"] == "pending"
    assert float(body["total"]) == 20

    assert get_product_stock(client, pid) == 3

    cart = client.get("/api/cart/", headers=auth_header(token)).json()
    assert len(cart["items"]) == 0


def test_checkout_insufficient_stock(client):
    token, _ = register(client, "buyer2@example.com")
    pid = seed_product(client, stock=1, price=10)
    _seed_cart(client, token, pid, 3)

    r = client.post("/api/orders/checkout", headers=auth_header(token))
    assert r.status_code == 409

    assert get_product_stock(client, pid) == 1

    cart = client.get("/api/cart/", headers=auth_header(token)).json()
    assert len(cart["items"]) == 1


def test_pay_and_repay(client):
    token, _ = register(client, "buyer3@example.com")
    pid = seed_product(client, stock=5, price=10)
    _seed_cart(client, token, pid, 1)

    co = client.post("/api/orders/checkout", headers=auth_header(token))
    assert co.status_code == 201
    order_id = co.json()["id"]

    pay = client.post(
        f"/api/orders/{order_id}/pay",
        headers=auth_header(token),
        json={"simulate": True},
    )
    assert pay.status_code == 200
    pbody = pay.json()
    assert pbody["status"] == "paid"
    assert pbody["paid_at"] is not None

    repay = client.post(
        f"/api/orders/{order_id}/pay",
        headers=auth_header(token),
        json={"simulate": True},
    )
    assert repay.status_code == 409


def test_orders_isolation(client):
    a_token, _ = register(client, "userA@example.com")
    b_token, _ = register(client, "userB@example.com")
    pid = seed_product(client, stock=5, price=10)
    _seed_cart(client, a_token, pid, 1)

    co = client.post("/api/orders/checkout", headers=auth_header(a_token))
    assert co.status_code == 201
    a_order_id = co.json()["id"]

    b_list = client.get("/api/orders/", headers=auth_header(b_token))
    assert b_list.status_code == 200
    assert all(o["id"] != a_order_id for o in b_list.json())

    b_detail = client.get(
        f"/api/orders/{a_order_id}", headers=auth_header(b_token)
    )
    assert b_detail.status_code in (403, 404)
