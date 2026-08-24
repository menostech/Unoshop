import uuid

from tests.helpers import make_glb, make_png


def _upload_model(client, auth_headers, name="Chair"):
    return client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": name},
        files={"file": ("chair.glb", make_glb(), "model/gltf-binary")},
    ).json()


def _upload_material(client, auth_headers, name="Oak"):
    return client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": name},
        files={"file": ("oak.png", make_png(), "image/png")},
    ).json()


def _create_product(client, auth_headers, name="Sofa"):
    return client.post(
        "/api/admin/products", headers=auth_headers, json={"name": name}
    ).json()


def test_create_minimal_product(client, auth_headers):
    response = client.post("/api/admin/products", headers=auth_headers, json={"name": "Sofa"})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Sofa"
    assert body["id"]
    assert body["binding"] is None


def test_list_products_requires_auth(client):
    assert client.get("/api/admin/products").status_code == 401


def test_bind_product_creates_binding(client, auth_headers):
    product = _create_product(client, auth_headers)
    model = _upload_model(client, auth_headers)
    m1 = _upload_material(client, auth_headers, "Oak")
    m2 = _upload_material(client, auth_headers, "Walnut")
    response = client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": model["id"], "material_ids": [m1["id"], m2["id"]]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["model_id"] == model["id"]
    assert body["material_ids"] == [m1["id"], m2["id"]]
    listing = client.get("/api/admin/products", headers=auth_headers).json()
    assert listing[0]["binding"]["model_id"] == model["id"]


def test_rebind_updates_existing_binding(client, auth_headers):
    product = _create_product(client, auth_headers)
    model1 = _upload_model(client, auth_headers, "Chair A")
    model2 = _upload_model(client, auth_headers, "Chair B")
    m1 = _upload_material(client, auth_headers, "Oak")
    m2 = _upload_material(client, auth_headers, "Walnut")
    client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": model1["id"], "material_ids": [m1["id"]]},
    )
    response = client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": model2["id"], "material_ids": [m2["id"]]},
    )
    assert response.status_code == 200
    assert response.json()["model_id"] == model2["id"]
    assert response.json()["material_ids"] == [m2["id"]]


def test_bind_missing_product_404(client, auth_headers):
    model = _upload_model(client, auth_headers)
    m1 = _upload_material(client, auth_headers)
    response = client.put(
        f"/api/admin/products/{uuid.uuid4()}/binding",
        headers=auth_headers,
        json={"model_id": model["id"], "material_ids": [m1["id"]]},
    )
    assert response.status_code == 404


def test_bind_missing_model_404_and_binding_unchanged(client, auth_headers):
    product = _create_product(client, auth_headers)
    model = _upload_model(client, auth_headers)
    m1 = _upload_material(client, auth_headers, "Oak")
    m2 = _upload_material(client, auth_headers, "Walnut")
    client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": model["id"], "material_ids": [m1["id"]]},
    )
    response = client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": str(uuid.uuid4()), "material_ids": [m2["id"]]},
    )
    assert response.status_code == 404
    listing = client.get("/api/admin/products", headers=auth_headers).json()
    assert listing[0]["binding"]["model_id"] == model["id"]
    assert listing[0]["binding"]["material_ids"] == [m1["id"]]


def test_bind_missing_material_404(client, auth_headers):
    product = _create_product(client, auth_headers)
    model = _upload_model(client, auth_headers)
    response = client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": model["id"], "material_ids": [str(uuid.uuid4())]},
    )
    assert response.status_code == 404


def test_binding_requires_at_least_one_material(client, auth_headers):
    product = _create_product(client, auth_headers)
    model = _upload_model(client, auth_headers)
    response = client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": model["id"], "material_ids": []},
    )
    assert response.status_code == 422


def test_public_product_detail_returns_model_and_materials_in_order(client, auth_headers):
    product = _create_product(client, auth_headers)
    model = _upload_model(client, auth_headers)
    m1 = _upload_material(client, auth_headers, "Oak")
    m2 = _upload_material(client, auth_headers, "Walnut")
    client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": model["id"], "material_ids": [m2["id"], m1["id"]]},
    )
    response = client.get(f"/api/products/{product['id']}")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Sofa"
    assert body["model"]["id"] == model["id"]
    assert body["model"]["asset_url"] == f"/api/assets/models/{model['id']}"
    assert [m["id"] for m in body["materials"]] == [m2["id"], m1["id"]]
    assert body["materials"][0]["asset_url"] == f"/api/assets/materials/{m2['id']}"


def test_public_product_detail_unbound_product(client, auth_headers):
    product = _create_product(client, auth_headers)
    response = client.get(f"/api/products/{product['id']}")
    assert response.status_code == 200
    assert response.json()["model"] is None
    assert response.json()["materials"] == []


def test_public_product_detail_404(client):
    response = client.get(f"/api/products/{uuid.uuid4()}")
    assert response.status_code == 404