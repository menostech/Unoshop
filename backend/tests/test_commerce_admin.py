from tests._commerce_helpers import (
    auth_header,
    create_user,
    get_product_stock,
    register,
    seed_product,
)


def _admin_token(client):
    tok, _ = create_user(client, "admin1@example.com", role="admin")
    return tok


def _paid_order(client, token, pid, qty=1):
    r = client.post(
        "/api/cart/items",
        headers=auth_header(token),
        json={"product_id": str(pid), "quantity": qty},
    )
    assert r.status_code == 201, r.text
    co = client.post("/api/orders/checkout", headers=auth_header(token))
    assert co.status_code == 201, co.text
    order_id = co.json()["id"]
    pay = client.post(
        f"/api/orders/{order_id}/pay",
        headers=auth_header(token),
        json={"simulate": True},
    )
    assert pay.status_code == 200, pay.text
    return order_id


def test_customer_blocked_from_admin_orders(client):
    cust_tok, _ = register(client, "plaincust@example.com")
    r = client.get("/api/admin/orders", headers=auth_header(cust_tok))
    assert r.status_code == 403


def test_admin_lists_orders(client):
    admin = _admin_token(client)
    r = client.get("/api/admin/orders", headers=auth_header(admin))
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_admin_valid_transition_shipped(client):
    cust_tok, _ = register(client, "custshipped@example.com")
    pid = seed_product(client, stock=5, price=10)
    order_id = _paid_order(client, cust_tok, pid)

    admin = _admin_token(client)
    r = client.post(
        f"/api/admin/orders/{order_id}/transition",
        headers=auth_header(admin),
        json={"status": "shipped"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "shipped"


def test_admin_invalid_transition_409(client):
    cust_tok, _ = register(client, "custpending@example.com")
    pid = seed_product(client, stock=5, price=10)
    r = client.post(
        "/api/cart/items",
        headers=auth_header(cust_tok),
        json={"product_id": str(pid), "quantity": 1},
    )
    assert r.status_code == 201
    co = client.post("/api/orders/checkout", headers=auth_header(cust_tok))
    assert co.status_code == 201
    order_id = co.json()["id"]

    admin = _admin_token(client)
    bad = client.post(
        f"/api/admin/orders/{order_id}/transition",
        headers=auth_header(admin),
        json={"status": "shipped"},
    )
    assert bad.status_code == 409


def test_cancel_restores_stock(client):
    cust_tok, _ = register(client, "custcancel@example.com")
    pid = seed_product(client, stock=5, price=10)
    order_id = _paid_order(client, cust_tok, pid)

    assert get_product_stock(client, pid) == 4

    admin = _admin_token(client)
    r = client.post(
        f"/api/admin/orders/{order_id}/transition",
        headers=auth_header(admin),
        json={"status": "cancelled"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "cancelled"
    assert get_product_stock(client, pid) == 5


def test_admin_role_change(client):
    cust_tok, cust_user = register(client, "roletarget@example.com")
    cust_id = cust_user["id"]
    admin = _admin_token(client)
    r = client.post(
        f"/api/admin/users/{cust_id}/role",
        headers=auth_header(admin),
        json={"role": "admin"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["role"] == "admin"


def test_admin_publish_includes_in_listing(client):
    pid = seed_product(client, published=False, stock=5, price=10)
    admin = _admin_token(client)
    r = client.post(
        f"/api/admin/products/{pid}/publish",
        headers=auth_header(admin),
        json={"published": True},
    )
    assert r.status_code == 200, r.text
    assert r.json()["published"] is True

    listing = client.get("/api/products/").json()
    assert str(pid) in [p["id"] for p in listing]
