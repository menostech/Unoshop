import uuid

from tests._commerce_helpers import seed_product, seed_product_with_binding


def test_list_only_published(client):
    pub = seed_product(client, published=True, name="Pub")
    unpub = seed_product(client, published=False, name="Unpub")
    r = client.get("/api/products/")
    assert r.status_code == 200
    ids = [p["id"] for p in r.json()]
    assert str(pub) in ids
    assert str(unpub) not in ids


def test_detail_with_binding_has_asset_url(client):
    pid = seed_product_with_binding(client)
    r = client.get(f"/api/products/{pid}")
    assert r.status_code == 200
    body = r.json()
    assert body["model"] is not None
    assert body["model"]["asset_url"] == f"/api/assets/models/{body['model']['id']}"
    assert len(body["materials"]) == 1
    assert body["materials"][0]["asset_url"].startswith("/api/assets/materials/")


def test_detail_unknown_404(client):
    r = client.get(f"/api/products/{uuid.uuid4()}")
    assert r.status_code == 404
