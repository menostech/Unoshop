from tests._commerce_helpers import auth_header, login, register


def test_register_returns_token_and_customer(client):
    token, user = register(client, "alice@example.com")
    assert token
    assert user["id"]
    assert user["email"] == "alice@example.com"
    assert user["role"] == "customer"


def test_login_wrong_password_401(client):
    register(client, "bob@example.com", "rightpass")
    r = client.post(
        "/api/auth/login",
        json={"email": "bob@example.com", "password": "wrongpass"},
    )
    assert r.status_code == 401


def test_login_correct_returns_token(client):
    register(client, "carol@example.com", "secret")
    token = login(client, "carol@example.com", "secret")
    assert token


def test_me_with_token_returns_user(client):
    token, user = register(client, "dave@example.com")
    r = client.get("/api/auth/me", headers=auth_header(token))
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == user["id"]
    assert body["email"] == "dave@example.com"


def test_me_without_token_401_or_403(client):
    r = client.get("/api/auth/me")
    assert r.status_code in (401, 403)


def test_register_duplicate_email_409(client):
    register(client, "erin@example.com")
    r = client.post(
        "/api/auth/register",
        json={"email": "erin@example.com", "password": "whatever"},
    )
    assert r.status_code == 409
