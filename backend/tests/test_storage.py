import pytest

from app.services.storage import StorageError, StorageService
from tests.helpers import make_glb, make_jpeg, make_png, make_webp


def test_save_model_stores_glb_under_models_dir(tmp_path):
    svc = StorageService(tmp_path)
    rel = svc.save_model(make_glb(), "chair.glb", max_size_mb=1)
    assert rel.startswith("models/")
    assert rel.endswith(".glb")
    assert (tmp_path / rel).is_file()
    assert (tmp_path / rel).read_bytes() == make_glb()


def test_save_model_rejects_wrong_extension(tmp_path):
    svc = StorageService(tmp_path)
    with pytest.raises(StorageError):
        svc.save_model(make_glb(), "chair.obj", max_size_mb=1)


def test_save_model_rejects_invalid_magic_bytes(tmp_path):
    svc = StorageService(tmp_path)
    with pytest.raises(StorageError):
        svc.save_model(b"NOTAGLB" + b"\x00" * 16, "chair.glb", max_size_mb=1)


def test_save_model_rejects_oversized(tmp_path):
    svc = StorageService(tmp_path)
    with pytest.raises(StorageError):
        svc.save_model(make_glb() + b"\x00" * (1024 * 1024), "chair.glb", max_size_mb=1)


def test_save_material_accepts_png_jpeg_webp(tmp_path):
    svc = StorageService(tmp_path)
    for ext, content in (("png", make_png()), ("jpg", make_jpeg()), ("webp", make_webp())):
        rel = svc.save_material(content, f"tex.{ext}", max_size_mb=1)
        assert rel.startswith("materials/")
        assert rel.endswith(f".{ext}")


def test_save_material_rejects_bad_extension_and_bad_magic(tmp_path):
    svc = StorageService(tmp_path)
    with pytest.raises(StorageError):
        svc.save_material(make_png(), "tex.gif", max_size_mb=1)
    with pytest.raises(StorageError):
        svc.save_material(b"plain text", "tex.png", max_size_mb=1)


def test_save_material_rejects_oversized(tmp_path):
    svc = StorageService(tmp_path)
    with pytest.raises(StorageError):
        svc.save_material(make_png() + b"\x00" * (1024 * 1024), "tex.png", max_size_mb=1)


def test_delete_removes_file_and_is_idempotent(tmp_path):
    svc = StorageService(tmp_path)
    rel = svc.save_model(make_glb(), "chair.glb", max_size_mb=1)
    svc.delete(rel)
    assert not (tmp_path / rel).exists()
    svc.delete(rel)


def test_resolve_returns_path_under_base_dir(tmp_path):
    svc = StorageService(tmp_path)
    rel = svc.save_material(make_png(), "tex.png", max_size_mb=1)
    assert svc.resolve(rel) == tmp_path / rel
