from tests.helpers import make_png


def test_upload_material_success(client, app, auth_headers):
    response = client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": "Oak", "description": "Wood grain", "tags": '["wood"]'},
        files={"file": ("oak.png", make_png(), "image/png")},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Oak"
    assert body["tags"] == ["wood"]
    assert body["original_filename"] == "oak.png"
    assert body["texture_map"]["albedo"] == body["file_path"]
    assert body["asset_url"] == f"/api/assets/materials/{body['id']}"
    assert app.state.storage.resolve(body["file_path"]).is_file()


def test_upload_material_rejects_oversized(client, auth_headers):
    oversized = make_png() + b"\x00" * (1024 * 1024)
    response = client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": "Big"},
        files={"file": ("big.png", oversized, "image/png")},
    )
    assert response.status_code == 400
    assert client.get("/api/admin/materials", headers=auth_headers).json() == []


def test_upload_material_rejects_bad_extension_and_magic(client, auth_headers):
    bad_ext = client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": "Bad"},
        files={"file": ("tex.gif", make_png(), "image/gif")},
    )
    assert bad_ext.status_code == 400
    bad_magic = client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": "Bad"},
        files={"file": ("tex.png", b"not an image", "image/png")},
    )
    assert bad_magic.status_code == 400


def test_list_and_get_materials(client, auth_headers):
    client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": "Oak"},
        files={"file": ("oak.png", make_png(), "image/png")},
    )
    listing = client.get("/api/admin/materials", headers=auth_headers).json()
    assert len(listing) == 1
    material_id = listing[0]["id"]
    detail = client.get(f"/api/admin/materials/{material_id}", headers=auth_headers)
    assert detail.status_code == 200
    assert detail.json()["name"] == "Oak"


def test_patch_material_updates_metadata(client, auth_headers):
    material_id = client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": "Oak"},
        files={"file": ("oak.png", make_png(), "image/png")},
    ).json()["id"]
    response = client.patch(
        f"/api/admin/materials/{material_id}",
        headers=auth_headers,
        json={"name": "Dark Oak", "tags": ["dark", "wood"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Dark Oak"
    assert body["tags"] == ["dark", "wood"]


def test_delete_material_removes_record_and_file(client, app, auth_headers):
    uploaded = client.post(
        "/api/admin/materials",
        headers=auth_headers,
        data={"name": "Oak"},
        files={"file": ("oak.png", make_png(), "image/png")},
    ).json()
    response = client.delete(f"/api/admin/materials/{uploaded['id']}", headers=auth_headers)
    assert response.status_code == 204
    assert not app.state.storage.resolve(uploaded["file_path"]).exists()
    assert client.get(f"/api/admin/materials/{uploaded['id']}", headers=auth_headers).status_code == 404


def test_materials_require_auth(client):
    assert client.post("/api/admin/materials", data={}, files={}).status_code == 401