import uuid

from tests.helpers import make_glb, make_png


def _upload_model(client, auth_headers, name="Chair", filename="chair.glb"):
    return client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": name},
        files={"file": (filename, make_glb(), "model/gltf-binary")},
    ).json()


def _upload_material(client, auth_headers, name="Oak", filename="oak.png"):
    return client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": name},
        files={"file": (filename, make_png(), "image/png")},
    ).json()


def test_model_asset_serves_uploaded_bytes(client, auth_headers):
    model = _upload_model(client, auth_headers)
    response = client.get(model["asset_url"])
    assert response.status_code == 200
    assert response.content == make_glb()


def test_material_asset_serves_uploaded_bytes_with_image_content_type(client, auth_headers):
    material = _upload_material(client, auth_headers)
    response = client.get(material["asset_url"])
    assert response.status_code == 200
    assert response.content == make_png()
    assert response.headers["content-type"].startswith("image/")


def test_model_asset_404_for_unknown_id(client):
    response = client.get(f"/api/assets/models/{uuid.uuid4()}")
    assert response.status_code == 404


def test_material_asset_404_for_unknown_id(client):
    response = client.get(f"/api/assets/materials/{uuid.uuid4()}")
    assert response.status_code == 404


def test_asset_404_when_stored_file_missing(client, app, auth_headers):
    model = _upload_model(client, auth_headers)
    app.state.storage.delete(model["file_path"])
    response = client.get(model["asset_url"])
    assert response.status_code == 404