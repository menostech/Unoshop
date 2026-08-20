from tests.helpers import make_glb, make_png


def test_full_flow_upload_bind_and_read_public(client, app, auth_headers):
    model = client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": "Sofa", "tags": '["furniture"]'},
        files={"file": ("sofa.glb", make_glb(), "model/gltf-binary")},
    ).json()
    material = client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": "Linen"},
        files={"file": ("linen.png", make_png(), "image/png")},
    ).json()
    product = client.post(
        "/api/admin/products", headers=auth_headers, json={"name": "Sofa 3-Seater"}
    ).json()
    bind = client.put(
        f"/api/admin/products/{product['id']}/binding",
        headers=auth_headers,
        json={"model_id": model["id"], "material_ids": [material["id"]]},
    )
    assert bind.status_code == 200

    detail = client.get(f"/api/products/{product['id']}").json()
    assert detail["model"]["name"] == "Sofa"
    assert detail["materials"][0]["name"] == "Linen"

    assert client.get(model["asset_url"]).content == make_glb()
    assert client.get(material["asset_url"]).content == make_png()

    assert client.delete(
        f"/api/admin/models/{model['id']}", headers=auth_headers
    ).status_code == 204
    assert client.get(model["asset_url"]).status_code == 404