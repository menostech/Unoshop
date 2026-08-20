from tests.helpers import make_glb


def test_upload_model_success(client, app, auth_headers):
    response = client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": "Chair", "description": "Wooden chair", "tags": '["wood","modern"]'},
        files={"file": ("chair.glb", make_glb(), "model/gltf-binary")},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Chair"
    assert body["tags"] == ["wood", "modern"]
    assert body["original_filename"] == "chair.glb"
    assert body["asset_url"] == f"/api/assets/models/{body['id']}"
    assert app.state.storage.resolve(body["file_path"]).is_file()


def test_upload_model_rejects_unsupported_extension(client, auth_headers):
    response = client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": "Chair"},
        files={"file": ("chair.obj", b"not a glb", "application/octet-stream")},
    )
    assert response.status_code == 400
    assert client.get("/api/admin/models", headers=auth_headers).json() == []


def test_upload_model_rejects_invalid_magic_bytes(client, auth_headers):
    response = client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": "Chair"},
        files={"file": ("chair.glb", b"NOTAGLB" + b"\x00" * 16, "model/gltf-binary")},
    )
    assert response.status_code == 400


def test_list_and_get_models(client, auth_headers):
    client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": "Chair"},
        files={"file": ("chair.glb", make_glb(), "model/gltf-binary")},
    )
    listing = client.get("/api/admin/models", headers=auth_headers).json()
    assert len(listing) == 1
    model_id = listing[0]["id"]
    detail = client.get(f"/api/admin/models/{model_id}", headers=auth_headers)
    assert detail.status_code == 200
    assert detail.json()["name"] == "Chair"


def test_get_model_404(client, auth_headers):
    response = client.get(
        "/api/admin/models/00000000-0000-0000-0000-000000000000",
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_patch_model_updates_metadata(client, auth_headers):
    model_id = client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": "Chair", "description": "Old"},
        files={"file": ("chair.glb", make_glb(), "model/gltf-binary")},
    ).json()["id"]
    response = client.patch(
        f"/api/admin/models/{model_id}",
        headers=auth_headers,
        json={"name": "Armchair", "tags": ["luxury"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Armchair"
    assert body["description"] == "Old"
    assert body["tags"] == ["luxury"]


def test_delete_model_removes_record_and_file(client, app, auth_headers):
    uploaded = client.post(
        "/api/admin/models",
        headers=auth_headers,
        data={"name": "Chair"},
        files={"file": ("chair.glb", make_glb(), "model/gltf-binary")},
    ).json()
    response = client.delete(f"/api/admin/models/{uploaded['id']}", headers=auth_headers)
    assert response.status_code == 204
    assert not app.state.storage.resolve(uploaded["file_path"]).exists()
    assert client.get(f"/api/admin/models/{uploaded['id']}", headers=auth_headers).status_code == 404


def test_models_require_auth(client):
    assert client.post("/api/admin/models", data={}, files={}).status_code == 401
