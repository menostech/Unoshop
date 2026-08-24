import uuid
from decimal import Decimal

from app.core.security import create_access_token, hash_password
from app.models.entities import Material, Model, Product, ProductModelBinding
from app.models.user import User


def register(client, email, password="password123"):
    r = client.post("/api/auth/register", json={"email": email, "password": password})
    assert r.status_code == 201, r.text
    body = r.json()
    return body["access_token"], body["user"]


def login(client, email, password="password123"):
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def create_user(client, email, role="customer", password="password123"):
    with client.app.state.sessionmaker() as s:
        u = User(email=email, password_hash=hash_password(password), role=role)
        s.add(u)
        s.commit()
        s.refresh(u)
        tok = create_access_token(subject=str(u.id), role=role)
    return tok, u.id


def seed_product(client, *, published=True, stock=5, price=10, name="Product"):
    with client.app.state.sessionmaker() as s:
        p = Product(
            name=name,
            price=Decimal(str(price)),
            stock=stock,
            published=published,
        )
        s.add(p)
        s.commit()
        s.refresh(p)
    return p.id


def seed_product_with_binding(client, *, published=True, stock=5, price=10):
    with client.app.state.sessionmaker() as s:
        p = Product(
            name="BoundProduct",
            price=Decimal(str(price)),
            stock=stock,
            published=published,
        )
        s.add(p)
        s.flush()
        m = Model(
            name="ModelA",
            file_path="/tmp/model.glb",
            original_filename="model.glb",
        )
        s.add(m)
        s.flush()
        mat = Material(
            name="MatA",
            file_path="/tmp/mat.png",
            original_filename="mat.png",
        )
        s.add(mat)
        s.flush()
        binding = ProductModelBinding(
            product_id=p.id,
            model_id=m.id,
            material_order=[str(mat.id)],
        )
        s.add(binding)
        s.commit()
        s.refresh(p)
    return p.id


def get_product_stock(client, pid):
    with client.app.state.sessionmaker() as s:
        p = s.get(Product, pid)
        return p.stock
