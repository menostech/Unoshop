import uuid
from pathlib import Path

MODEL_EXTENSIONS = {".glb"}
MATERIAL_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
GLB_MAGIC = b"glTF"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"
WEBP_MAGIC = b"WEBP"


class StorageError(ValueError):
    pass


class StorageService:
    def __init__(self, base_dir: Path):
        self.base_dir = Path(base_dir)
        self.models_dir = self.base_dir / "models"
        self.materials_dir = self.base_dir / "materials"

    def ensure_dirs(self) -> None:
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.materials_dir.mkdir(parents=True, exist_ok=True)

    def save_model(self, content: bytes, original_filename: str, max_size_mb: int) -> str:
        ext = self._extension(original_filename, MODEL_EXTENSIONS)
        self._check_size(content, max_size_mb, "Model")
        if not content.startswith(GLB_MAGIC):
            raise StorageError("File is not a valid GLB (missing glTF magic bytes)")
        return self._write(self.models_dir, ext, content)

    def save_material(self, content: bytes, original_filename: str, max_size_mb: int) -> str:
        ext = self._extension(original_filename, MATERIAL_EXTENSIONS)
        self._check_size(content, max_size_mb, "Material")
        if not self._valid_image_magic(content):
            raise StorageError("File is not a valid image (PNG, JPEG, or WebP)")
        return self._write(self.materials_dir, ext, content)

    def delete(self, relative_path: str) -> None:
        self.resolve(relative_path).unlink(missing_ok=True)

    def resolve(self, relative_path: str) -> Path:
        resolved = (self.base_dir / relative_path).resolve()
        if resolved != self.base_dir.resolve() and self.base_dir.resolve() not in (
            resolved.parents
        ):
            raise StorageError("Path escapes the storage directory")
        return resolved

    def _extension(self, filename: str, allowed: set[str]) -> str:
        ext = Path(filename).suffix.lower()
        if ext not in allowed:
            raise StorageError(f"Unsupported file extension: {ext or '(none)'}")
        return ext

    def _check_size(self, content: bytes, max_size_mb: int, label: str) -> None:
        if len(content) > max_size_mb * 1024 * 1024:
            raise StorageError(f"{label} exceeds size limit of {max_size_mb} MB")

    def _valid_image_magic(self, content: bytes) -> bool:
        if content.startswith(PNG_MAGIC) or content.startswith(JPEG_MAGIC):
            return True
        return content[:4] == b"RIFF" and content[8:12] == WEBP_MAGIC

    def _write(self, directory: Path, ext: str, content: bytes) -> str:
        directory.mkdir(parents=True, exist_ok=True)
        stored_name = f"{uuid.uuid4()}{ext}"
        (directory / stored_name).write_bytes(content)
        return f"{directory.name}/{stored_name}"
