---
change: model-management-3d
design-doc: docs/superpowers/specs/2026-08-20-model-management-3d-design.md
base-ref: 44f3bb5a53b6b00bd25a5a63ddd4a60042458a52
archived-with: 2026-08-21-model-management-3d
---

# Model Management 3D Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the model/material management backend (FastAPI + SQLAlchemy + SQLite, local disk storage, admin bearer-token auth) plus a Next.js admin UI, so admins can upload GLB models and textures, manage them, and bind products to a model + ordered material list.

**Architecture:** A fresh `backend/` FastAPI app with a module layout (`core/`, `models/`, `schemas/`, `routers/admin/`, `routers/public/`, `services/storage.py`) exposes an admin CRUD API under `/api/admin/*` guarded by a bearer token, and public read endpoints (`/api/products/{id}`, `/api/assets/...`) for downstream consumers. Uploaded files are validated (extension + magic bytes + size limit) and stored as `{uuid}.{ext}` under `backend/storage/{models,materials}/`, referenced by relative path on DB records. A fresh `frontend/` Next.js (App Router) admin route group (`/admin/models`, `/admin/materials`, `/admin/products`) talks to the API via a small `lib/api.ts` client with the token from env. All DB access goes through SQLAlchemy 2.0 typed ORM; dev schema is created with `create_all` on startup.

**Tech Stack:** Python 3.11+ · FastAPI · SQLAlchemy 2.0 · Pydantic v2 + pydantic-settings · python-multipart · SQLite · pytest + FastAPI TestClient (httpx) · Node 20+ · Next.js 15 · React 19 · TypeScript.

---

## Repository State & Conventions

- The repo is a fresh skeleton (single commit `44f3bb5 chore: initialize unoshop project skeleton`). **There is no `backend/` or `frontend/` yet �?this plan creates them.**
- All work happens on branch `comet/model-management-3d` in the worktree `D:\projects\unoshop\.worktrees\model-management-3d`.
- Backend runs from `backend/`; use the venv python explicitly on Windows: `.\.venv\Scripts\python.exe`.
- Tests run with `pytest` from `backend/` (see `backend/pytest.ini` for `pythonpath`).
- Storage is a runtime artifact: `backend/storage/` is gitignored; `StorageService.ensure_dirs()` creates it on startup. Tests always use `tmp_path`.
- The design doc resolves the GLB/glTF ambiguity: **only `.glb` files are accepted this phase** (glTF with external resources is a reserved future extension, per the "Model file format constraint" requirement).

## File Structure Map

```
backend/
├── .env.example                  # documented env vars (admin token, db url, storage, size limits)
├── requirements.txt              # pinned-ish deps
├── pytest.ini                    # testpaths + pythonpath
├── app/
�?  ├── __init__.py
�?  ├── main.py                   # create_app factory, lifespan (create_all + storage dirs), router wiring
�?  ├── core/
�?  �?  ├── __init__.py
�?  �?  ├── config.py             # Settings (pydantic-settings)
�?  �?  ├── db.py                 # Base, build_engine, build_sessionmaker, get_db
�?  �?  └── auth.py               # require_admin bearer dependency
�?  ├── models/
�?  �?  ├── __init__.py           # re-exports Model, Material, Product, ProductModelBinding
�?  �?  └── entities.py           # SQLAlchemy ORM entities
�?  ├── schemas/
�?  �?  ├── __init__.py
�?  �?  ├── model.py              # ModelCreate, ModelUpdate, ModelOut (+ computed asset_url)
�?  �?  ├── material.py           # MaterialCreate, MaterialUpdate, MaterialOut (+ computed asset_url)
�?  �?  └── product.py            # ProductCreate, ProductOut, AdminProductOut, BindingIn, BindingOut,
�?  �?                            # PublicModelOut, PublicMaterialOut, ProductDetailOut
�?  ├── routers/
�?  �?  ├── __init__.py
�?  �?  ├── admin/
�?  �?  �?  ├── __init__.py       # aggregates admin routers, applies require_admin to /api/admin/*
�?  �?  �?  ├── models.py         # POST/GET/GET{id}/PATCH/DELETE /api/admin/models
�?  �?  �?  ├── materials.py      # POST/GET/GET{id}/PATCH/DELETE /api/admin/materials
�?  �?  �?  └── products.py       # POST/GET /api/admin/products, PUT .../products/{id}/binding
�?  �?  └── public/
�?  �?      ├── __init__.py       # aggregates public routers
�?  �?      ├── assets.py         # GET /api/assets/models/{id}, /api/assets/materials/{id}
�?  �?      └── products.py       # GET /api/products/{id}
�?  └── services/
�?      ├── __init__.py
�?      └── storage.py            # StorageService (validate, save, delete, resolve), StorageError
├── storage/                      # runtime uploads (gitignored; created on startup)
└── tests/
    ├── conftest.py               # settings/app/client/auth_headers fixtures
    ├── helpers.py                # make_glb, make_png, make_jpeg, make_webp
    ├── test_app.py
    ├── test_entities.py
    ├── test_storage.py
    ├── test_auth.py
    ├── test_models_api.py
    ├── test_materials_api.py
    ├── test_assets.py
    ├── test_products_api.py
    └── test_integration.py

frontend/
├── .env.local.example            # NEXT_PUBLIC_API_BASE_URL, NEXT_PUBLIC_ADMIN_API_TOKEN
├── package.json                  # next 15, react 19, typescript
├── tsconfig.json
├── next.config.ts
├── lib/
�?  └── api.ts                    # typed fetch client + assetUrl helper
├── components/
�?  └── edit-asset-form.tsx       # shared inline edit form (models + materials pages)
└── app/
    ├── globals.css
    ├── layout.tsx
    ├── page.tsx                  # redirects to /admin/models
    └── admin/
        ├── layout.tsx            # nav: Models | Materials | Products
        ├── models/page.tsx       # list + upload + edit + delete
        ├── materials/page.tsx    # list + upload + edit + delete + thumbnails
        └── products/page.tsx     # create product + binding editor (ordered materials)
```

## Task �?OpenSpec Mapping

| Plan task | openspec `tasks.md` | Capability spec coverage |
|---|---|---|
| T1 Backend scaffold | 1.1, 1.2, 1.3 | �?|
| T2 ORM entities + schemas | 2.1, 2.2, 2.3, 2.4 | schema foundation for all three capabilities |
| T3 Storage service | 3.1, 3.3 | model-management upload/storage + format constraint; material-library upload + oversized rejection |
| T4 Admin auth gate | 7.1 | �?|
| T5 Model management API | 4.1, 4.2, 4.3 | model-management CRUD scenarios |
| T6 Material library API | 5.1, 5.2, 5.3 | material-library CRUD + albedo texture_map |
| T7 Asset serving | 3.2 | asset URL scenarios (model-management, material-library) |
| T8 Product + binding API | 6.1, 6.2, 6.3 | product-model-binding all scenarios |
| T9 Integration sweep | 7.2 | end-to-end happy path + auth rejection |
| T10–T13 Admin UI | (design D7) | model-management "Admin management UI" requirement |
| T14 End-to-end verify | �?| all scenarios |

---

## Task 1: Backend Scaffold �?Config, DB, App Factory

**Files:**
- Create: `backend/.env.example`
- Create: `backend/requirements.txt`
- Create: `backend/pytest.ini`
- Create: `backend/app/__init__.py`, `backend/app/core/__init__.py` (empty)
- Create: `backend/app/core/config.py`
- Create: `backend/app/core/db.py`
- Create: `backend/app/main.py`
- Create: `backend/tests/__init__.py` (empty)
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/helpers.py`
- Create: `backend/tests/test_app.py`
- Modify: `.gitignore` (append backend/node ignores)

- [x] **Step 1: Write the failing test**

`backend/tests/test_app.py`:

```python
def test_app_starts_and_creates_all_tables(app, client):
    with app.state.engine.connect() as conn:
        tables = set(
            conn.exec_driver_sql(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).scalars()
        )
    assert {"models", "materials", "products", "product_model_bindings"} <= tables


def test_app_has_admin_and_public_routes(app):
    paths = {route.path for route in app.routes}
    assert "/api/admin/models" in paths
    assert "/api/assets/models/{model_id}" in paths
    assert "/api/products/{product_id}" in paths
```

- [x] **Step 2: Run the test to verify it fails**

First-time setup:

```
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Then:

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_app.py -v
```

Expected: FAIL �?`ModuleNotFoundError: No module named 'app'` (nothing exists yet).

- [x] **Step 3: Write the scaffold files**

`.gitignore` �?append this section to the existing file:

```gitignore

# >>> Backend >>>
__pycache__/
*.pyc
.pytest_cache/
.venv/
backend/storage/
backend/*.db
.env
# <<< Backend <<<

# >>> Frontend >>>
node_modules/
.next/
.env.local
# <<< Frontend <<<
```

`backend/.env.example`:

```text
ADMIN_API_TOKEN=dev-admin-token
DATABASE_URL=sqlite:///./unoshop.db
STORAGE_DIR=storage
MAX_MODEL_SIZE_MB=100
MAX_MATERIAL_SIZE_MB=10
```

`backend/requirements.txt`:

```text
fastapi==0.115.*
uvicorn[standard]==0.30.*
sqlalchemy==2.0.*
pydantic==2.*
pydantic-settings==2.*
python-multipart==0.0.*
httpx==0.27.*
pytest==8.*
```

`backend/pytest.ini`:

```ini
[pytest]
testpaths = tests
pythonpath = .
```

`backend/app/__init__.py`, `backend/app/core/__init__.py`, `backend/tests/__init__.py` �?empty files.

`backend/app/core/config.py`:

```python
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    admin_api_token: str = "dev-admin-token"
    database_url: str = "sqlite:///./unoshop.db"
    storage_dir: Path = Path("storage")
    max_model_size_mb: int = 100
    max_material_size_mb: int = 10
```

`backend/app/core/db.py`:

```python
from collections.abc import Iterator

from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    pass


def build_engine(database_url: str) -> Engine:
    kwargs: dict = {}
    if database_url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    return create_engine(database_url, **kwargs)


def build_sessionmaker(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.sessionmaker() as session:
        yield session
```

`backend/app/main.py`:

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import Settings
from app.core.db import Base, build_engine, build_sessionmaker
from app.routers.admin import router as admin_router
from app.routers.public import router as public_router
from app.services.storage import StorageService


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(app.state.engine)
        app.state.storage.ensure_dirs()
        yield

    app = FastAPI(title="Unoshop API", lifespan=lifespan)
    app.state.settings = settings
    app.state.engine = build_engine(settings.database_url)
    app.state.sessionmaker = build_sessionmaker(app.state.engine)
    app.state.storage = StorageService(settings.storage_dir)
    app.include_router(admin_router)
    app.include_router(public_router)
    return app


app = create_app()
```

Note: `main.py` imports `app.routers.admin`, `app.routers.public`, and `app.services.storage`, which do not exist yet. To keep this task self-contained, create minimal placeholder packages now; they get their real content in Tasks 3/4/5/8:

- `backend/app/services/__init__.py` �?empty
- `backend/app/services/storage.py`:

```python
class StorageService:
    def __init__(self, base_dir):
        self.base_dir = base_dir

    def ensure_dirs(self) -> None:
        (self.base_dir / "models").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "materials").mkdir(parents=True, exist_ok=True)
```

- `backend/app/routers/__init__.py` �?empty
- `backend/app/routers/admin/__init__.py`:

```python
from fastapi import APIRouter

router = APIRouter(prefix="/api/admin")
```

- `backend/app/routers/public/__init__.py`:

```python
from fastapi import APIRouter

router = APIRouter()
```

`backend/tests/helpers.py`:

```python
import struct


def make_glb() -> bytes:
    return b"glTF" + struct.pack("<II", 2, 12)


def make_png() -> bytes:
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR" + b"\x00" * 20


def make_jpeg() -> bytes:
    return b"\xff\xd8\xff\xe0" + b"\x00" * 16


def make_webp() -> bytes:
    return b"RIFF" + struct.pack("<I", 20) + b"WEBP" + b"VP8 " + b"\x00" * 8
```

`backend/tests/conftest.py`:

```python
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture()
def settings(tmp_path):
    return Settings(
        admin_api_token="test-admin-token",
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        storage_dir=tmp_path / "storage",
        max_model_size_mb=1,
        max_material_size_mb=1,
        _env_file=None,
    )


@pytest.fixture()
def app(settings):
    return create_app(settings)


@pytest.fixture()
def client(app):
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def auth_headers():
    return {"Authorization": "Bearer test-admin-token"}
```

- [x] **Step 4: Run the test to verify the scaffold works**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_app.py -v
```

Expected: `test_app_has_admin_and_public_routes` PASSES. `test_app_starts_and_creates_all_tables` FAILS on the missing `models`/`materials`/`products`/`product_model_bindings` tables �?that is expected because no ORM entities exist yet; Task 2 adds them and makes this test pass. Proceed.

- [x] **Step 5: Commit**

```bash
git add .gitignore backend
git commit -m "feat(backend): scaffold FastAPI app with config, db, and app factory"
```

---

## Task 2: ORM Entities + Pydantic Schemas

**Files:**
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/entities.py`
- Create: `backend/app/schemas/__init__.py`
- Create: `backend/app/schemas/model.py`
- Create: `backend/app/schemas/material.py`
- Create: `backend/app/schemas/product.py`
- Create: `backend/tests/test_entities.py`

- [x] **Step 1: Write the failing test**

`backend/tests/test_entities.py`:

```python
import uuid
from datetime import datetime, timezone

from app.models import Material, Model, Product, ProductModelBinding
from app.schemas.material import MaterialOut
from app.schemas.model import ModelOut

NOW = datetime.now(timezone.utc)


def test_model_out_includes_asset_url():
    record = Model(
        id=uuid.uuid4(),
        name="Chair",
        description="",
        tags=["wood"],
        file_path="models/abc.glb",
        original_filename="chair.glb",
        created_at=NOW,
        updated_at=NOW,
    )
    out = ModelOut.model_validate(record)
    assert out.asset_url == f"/api/assets/models/{record.id}"
    assert out.tags == ["wood"]


def test_material_out_includes_asset_url_and_texture_map():
    record = Material(
        id=uuid.uuid4(),
        name="Oak",
        description="",
        tags=[],
        texture_map={"albedo": "materials/xyz.png"},
        file_path="materials/xyz.png",
        original_filename="oak.png",
        created_at=NOW,
        updated_at=NOW,
    )
    out = MaterialOut.model_validate(record)
    assert out.asset_url == f"/api/assets/materials/{record.id}"
    assert out.texture_map["albedo"] == "materials/xyz.png"


def test_entities_have_expected_columns(app, client):
    with app.state.engine.connect() as conn:
        cols = {
            table: {
                row[1]
                for row in conn.exec_driver_sql(f"PRAGMA table_info({table})").all()
            }
            for table in ("models", "materials", "products", "product_model_bindings")
        }
    assert {"id", "name", "tags", "file_path", "original_filename"} <= cols["models"]
    assert {"id", "name", "texture_map", "file_path"} <= cols["materials"]
    assert {"id", "name"} <= cols["products"]
    assert {"product_id", "model_id", "material_order"} <= cols["product_model_bindings"]


def test_binding_is_unique_per_product(app, client):
    with app.state.sessionmaker() as session:
        p1, p2 = Product(name="A"), Product(name="B")
        session.add_all([p1, p2])
        session.commit()
        session.add_all(
            [
                ProductModelBinding(product_id=p1.id, model_id=uuid.uuid4(), material_order=[]),
                ProductModelBinding(product_id=p2.id, model_id=uuid.uuid4(), material_order=[]),
            ]
        )
        session.commit()
    assert ProductModelBinding.__table__.columns["product_id"].unique
```

- [x] **Step 2: Run the test to verify it fails**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_entities.py -v
```

Expected: FAIL �?`ModuleNotFoundError: No module named 'app.models'`.

> **Deviation (build-time fix):** The original test block in this plan was buggy and was corrected during execution:
> 1. `Model`/`Material` constructed without `created_at`/`updated_at` failed `model_validate` (column `default=` applies at flush, not construction) �?added `NOW` timestamp args.
> 2. `PRAGMA table_info(...).scalars()` returns `cid` integers, not column names �?changed to `.all()` and read `row[1]` (name column).
> The corrected tests are what is committed in this task.

- [x] **Step 3: Write the entities and schemas**

`backend/app/models/entities.py`:

```python
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Model(Base):
    __tablename__ = "models"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    file_path: Mapped[str] = mapped_column(String(512))
    original_filename: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    texture_map: Mapped[dict] = mapped_column(JSON, default=dict)
    file_path: Mapped[str] = mapped_column(String(512))
    original_filename: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )


class Product(Base):
    __tablename__ = "products"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )


class ProductModelBinding(Base):
    __tablename__ = "product_model_bindings"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("products.id"), unique=True
    )
    model_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("models.id"))
    material_order: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )
```

`backend/app/models/__init__.py`:

```python
from app.models.entities import Material, Model, Product, ProductModelBinding

__all__ = ["Material", "Model", "Product", "ProductModelBinding"]
```

`backend/app/schemas/__init__.py` �?empty file.

`backend/app/schemas/model.py`:

```python
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field


class ModelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = ""
    tags: list[str] = []


class ModelUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    tags: list[str] | None = None


class ModelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str
    tags: list[str]
    file_path: str
    original_filename: str
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def asset_url(self) -> str:
        return f"/api/assets/models/{self.id}"
```

`backend/app/schemas/material.py`:

```python
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field


class MaterialCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = ""
    tags: list[str] = []


class MaterialUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    tags: list[str] | None = None


class MaterialOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str
    tags: list[str]
    texture_map: dict
    file_path: str
    original_filename: str
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def asset_url(self) -> str:
        return f"/api/assets/materials/{self.id}"
```

`backend/app/schemas/product.py`:

```python
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    created_at: datetime
    updated_at: datetime


class BindingIn(BaseModel):
    model_id: uuid.UUID
    material_ids: list[uuid.UUID] = Field(min_length=1)


class BindingOut(BaseModel):
    product_id: uuid.UUID
    model_id: uuid.UUID
    material_ids: list[uuid.UUID]


class AdminProductOut(ProductOut):
    binding: BindingOut | None = None


class PublicModelOut(BaseModel):
    id: uuid.UUID
    name: str
    asset_url: str


class PublicMaterialOut(BaseModel):
    id: uuid.UUID
    name: str
    asset_url: str


class ProductDetailOut(BaseModel):
    id: uuid.UUID
    name: str
    model: PublicModelOut | None = None
    materials: list[PublicMaterialOut] = []
```

- [x] **Step 4: Run the test to verify it passes**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_entities.py tests/test_app.py -v
```

Expected: PASS (6 passed).

- [x] **Step 5: Commit**

```bash
git add backend/app/models backend/app/schemas backend/tests/test_entities.py
git commit -m "feat(backend): add ORM entities and pydantic schemas"
```

---

## Task 3: Storage Service �?Validation, Writes, Deletes

**Files:**
- Modify: `backend/app/services/storage.py` (replace placeholder)
- Create: `backend/tests/test_storage.py`

- [x] **Step 1: Write the failing test**

`backend/tests/test_storage.py`:

```python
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
```

- [x] **Step 2: Run the test to verify it fails**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_storage.py -v
```

Expected: FAIL �?placeholder `StorageService` has no `save_model`/`save_material`.

- [x] **Step 3: Write the real storage service**

`backend/app/services/storage.py` (replace the placeholder from Task 1):

```python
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
        return self.base_dir / relative_path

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
```

- [x] **Step 4: Run the test to verify it passes**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_storage.py -v
```

Expected: PASS (9 passed). Also re-run the full suite so far:

```
.\.venv\Scripts\python.exe -m pytest -v
```

Expected: PASS (13 passed).

- [x] **Step 5: Commit**

```bash
git add backend/app/services/storage.py backend/tests/test_storage.py
git commit -m "feat(backend): add storage service with format validation and size limits"
```

---

## Task 4: Admin Auth Gate

**Files:**
- Create: `backend/app/core/auth.py`
- Modify: `backend/app/routers/admin/__init__.py` (add `require_admin` dependency)
- Create: `backend/tests/test_auth.py`

- [x] **Step 1: Write the failing test**

`backend/tests/test_auth.py`:

```python
def test_admin_route_rejects_missing_token(client):
    assert client.get("/api/admin/models").status_code == 401


def test_admin_route_rejects_wrong_token(client):
    response = client.get("/api/admin/models", headers={"Authorization": "Bearer wrong-token"})
    assert response.status_code == 401


def test_admin_route_accepts_valid_token(client, auth_headers):
    response = client.get("/api/admin/models", headers=auth_headers)
    assert response.status_code == 200


def test_public_routes_need_no_token(client):
    response = client.get("/api/products/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
```

- [x] **Step 2: Run the test to verify it fails**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_auth.py -v
```

Expected: FAIL �?`test_admin_route_accepts_valid_token` returns 200 already? No: currently no auth at all, so missing-token request returns 200 too (`[]`), i.e. `test_admin_route_rejects_missing_token` fails. Either way, at least one test fails.

- [x] **Step 3: Write the auth dependency**

`backend/app/core/auth.py`:

```python
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

_bearer = HTTPBearer(auto_error=False)


def require_admin(
    request: Request,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_bearer)
    ] = None,
) -> None:
    settings = request.app.state.settings
    if credentials is None or credentials.credentials != settings.admin_api_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing admin token",
        )
```

`backend/app/routers/admin/__init__.py` (replace placeholder):

```python
from fastapi import APIRouter, Depends

from app.core.auth import require_admin

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
```

Note: the admin router has no sub-routers included yet (Tasks 5, 6, 8 add them), so `/api/admin/models` still 404s. The auth tests pass only if the route exists �?add a temporary route in the next step's tests? No: instead, add the models router in Task 5 first and keep this task's tests in `test_auth.py`, but make `test_admin_route_accepts_valid_token` wait for Task 5. To keep this task self-contained, verify auth behavior against a temporary echo route added below, then Task 5's router supersedes it.

Add to `backend/app/routers/admin/__init__.py` (temporary, removed in Task 5):

```python
from fastapi import APIRouter, Depends

from app.core.auth import require_admin

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])


@router.get("/ping")
def ping():
    return {"ok": True}
```

- [x] **Step 4: Run the test to verify it passes**

Adjust `backend/tests/test_auth.py` to hit the models route instead of a temp ping:

```python
def test_admin_route_rejects_missing_token(client):
    assert client.get("/api/admin/models").status_code == 401


def test_admin_route_rejects_wrong_token(client):
    response = client.get("/api/admin/models", headers={"Authorization": "Bearer wrong-token"})
    assert response.status_code == 401


def test_admin_route_accepts_valid_token(client, auth_headers):
    response = client.get("/api/admin/models", headers=auth_headers)
    assert response.status_code == 200


def test_public_routes_need_no_token(client):
    response = client.get("/api/products/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
```

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_auth.py -v
```

Expected: PASS (4 passed).

> **Deviation (build-time fix):** The original T4 tests hit a temporary `/api/admin/ping` route that Task 5 removes (replacing `admin/__init__.py` with the models router) while T5's verification step runs `test_auth.py` together with `test_models_api.py`. To keep the auth tests meaningful past T5, they were repointed at the real `/api/admin/models` route (auth dependency applies there). The committed tests are what is shown above.

- [x] **Step 5: Commit**

```bash
git add backend/app/core/auth.py backend/app/routers/admin/__init__.py backend/tests/test_auth.py
git commit -m "feat(backend): guard admin routes with bearer token"
```

---

## Task 5: Model Management API

**Files:**
- Create: `backend/app/routers/admin/models.py`
- Modify: `backend/app/routers/admin/__init__.py` (include models router, drop temp ping)
- Create: `backend/tests/test_models_api.py`

- [x] **Step 1: Write the failing test**

`backend/tests/test_models_api.py`:

```python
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
```

- [x] **Step 2: Run the test to verify it fails**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_models_api.py -v
```

Expected: FAIL �?404 (no models router yet).

- [x] **Step 3: Write the models router**

`backend/app/routers/admin/models.py`:

```python
import json
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Model
from app.schemas.model import ModelOut, ModelUpdate
from app.services.storage import StorageError

router = APIRouter(prefix="/models", tags=["admin models"])


def _get_model_or_404(db: Session, model_id: uuid.UUID) -> Model:
    record = db.get(Model, model_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Model not found")
    return record


def _parse_tags(tags: str) -> list[str]:
    try:
        parsed = json.loads(tags)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="tags must be a JSON array of strings")
    if not isinstance(parsed, list) or not all(isinstance(t, str) for t in parsed):
        raise HTTPException(status_code=400, detail="tags must be a JSON array of strings")
    return parsed


@router.post("", response_model=ModelOut, status_code=201)
async def create_model(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    file: Annotated[UploadFile, File()],
    name: Annotated[str, Form(min_length=1, max_length=255)],
    description: Annotated[str, Form()] = "",
    tags: Annotated[str, Form()] = "[]",
):
    settings = request.app.state.settings
    storage = request.app.state.storage
    content = await file.read()
    try:
        rel_path = storage.save_model(content, file.filename or "", settings.max_model_size_mb)
    except StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    record = Model(
        name=name,
        description=description,
        tags=_parse_tags(tags),
        file_path=rel_path,
        original_filename=file.filename or "",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[ModelOut])
def list_models(db: Annotated[Session, Depends(get_db)]):
    return db.scalars(select(Model).order_by(Model.created_at.desc())).all()


@router.get("/{model_id}", response_model=ModelOut)
def get_model(model_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]):
    return _get_model_or_404(db, model_id)


@router.patch("/{model_id}", response_model=ModelOut)
def update_model(
    model_id: uuid.UUID,
    payload: ModelUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    record = _get_model_or_404(db, model_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{model_id}", status_code=204)
def delete_model(
    model_id: uuid.UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    record = _get_model_or_404(db, model_id)
    request.app.state.storage.delete(record.file_path)
    db.delete(record)
    db.commit()
    return Response(status_code=204)
```

`backend/app/routers/admin/__init__.py` (replace the ping version):

```python
from fastapi import APIRouter, Depends

from app.core.auth import require_admin
from app.routers.admin import models

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
router.include_router(models.router)
```

- [x] **Step 4: Run the test to verify it passes**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_models_api.py tests/test_auth.py -v
```

Expected: PASS (4 + 8 = 12 passed).

- [x] **Step 5: Commit**

```bash
git add backend/app/routers/admin
git commit -m "feat(backend): add model management CRUD API with multipart upload"
```

---

## Task 6: Material Library API

**Files:**
- Create: `backend/app/routers/admin/materials.py`
- Modify: `backend/app/routers/admin/__init__.py` (include materials router)
- Create: `backend/tests/test_materials_api.py`

- [x] **Step 1: Write the failing test**

`backend/tests/test_materials_api.py`:

```python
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
```

- [x] **Step 2: Run the test to verify it fails**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_materials_api.py -v
```

Expected: FAIL �?404 (no materials router yet).

- [x] **Step 3: Write the materials router**

`backend/app/routers/admin/materials.py`:

```python
import json
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Material
from app.schemas.material import MaterialOut, MaterialUpdate
from app.services.storage import StorageError

router = APIRouter(prefix="/materials", tags=["admin materials"])


def _get_material_or_404(db: Session, material_id: uuid.UUID) -> Material:
    record = db.get(Material, material_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Material not found")
    return record


def _parse_tags(tags: str) -> list[str]:
    try:
        parsed = json.loads(tags)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="tags must be a JSON array of strings")
    if not isinstance(parsed, list) or not all(isinstance(t, str) for t in parsed):
        raise HTTPException(status_code=400, detail="tags must be a JSON array of strings")
    return parsed


@router.post("", response_model=MaterialOut, status_code=201)
async def create_material(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    file: Annotated[UploadFile, File()],
    name: Annotated[str, Form(min_length=1, max_length=255)],
    description: Annotated[str, Form()] = "",
    tags: Annotated[str, Form()] = "[]",
):
    settings = request.app.state.settings
    storage = request.app.state.storage
    content = await file.read()
    try:
        rel_path = storage.save_material(content, file.filename or "", settings.max_material_size_mb)
    except StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    record = Material(
        name=name,
        description=description,
        tags=_parse_tags(tags),
        texture_map={"albedo": rel_path},
        file_path=rel_path,
        original_filename=file.filename or "",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("", response_model=list[MaterialOut])
def list_materials(db: Annotated[Session, Depends(get_db)]):
    return db.scalars(select(Material).order_by(Material.created_at.desc())).all()


@router.get("/{material_id}", response_model=MaterialOut)
def get_material(material_id: uuid.UUID, db: Annotated[Session, Depends(get_db)]):
    return _get_material_or_404(db, material_id)


@router.patch("/{material_id}", response_model=MaterialOut)
def update_material(
    material_id: uuid.UUID,
    payload: MaterialUpdate,
    db: Annotated[Session, Depends(get_db)],
):
    record = _get_material_or_404(db, material_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{material_id}", status_code=204)
def delete_material(
    material_id: uuid.UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    record = _get_material_or_404(db, material_id)
    request.app.state.storage.delete(record.file_path)
    db.delete(record)
    db.commit()
    return Response(status_code=204)
```

`backend/app/routers/admin/__init__.py` (replace):

```python
from fastapi import APIRouter, Depends

from app.core.auth import require_admin
from app.routers.admin import materials, models

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
router.include_router(models.router)
router.include_router(materials.router)
```

- [x] **Step 4: Run the test to verify it passes**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_materials_api.py -v
```

Expected: PASS (7 passed). Then run the full backend suite:

```
.\.venv\Scripts\python.exe -m pytest -v
```

Expected: PASS (all green).

- [x] **Step 5: Commit**

```bash
git add backend/app/routers/admin
git commit -m "feat(backend): add material library CRUD API with albedo texture map"
```

---

## Task 7: Asset Serving (Public)

**Files:**
- Create: `backend/app/routers/public/assets.py`
- Modify: `backend/app/routers/public/__init__.py` (include assets router)
- Create: `backend/tests/test_assets.py`

- [x] **Step 1: Write the failing test**

`backend/tests/test_assets.py`:

```python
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
```

- [x] **Step 2: Run the test to verify it fails**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_assets.py -v
```

Expected: FAIL �?404 (no assets router yet).

- [x] **Step 3: Write the assets router**

`backend/app/routers/public/assets.py`:

```python
import mimetypes
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Material, Model

router = APIRouter(tags=["public assets"])


def _file_response(request: Request, relative_path: str) -> FileResponse:
    path = request.app.state.storage.resolve(relative_path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Stored file not found")
    media_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return FileResponse(path, media_type=media_type)


@router.get("/api/assets/models/{model_id}")
def get_model_asset(
    model_id: uuid.UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    record = db.get(Model, model_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Model not found")
    return _file_response(request, record.file_path)


@router.get("/api/assets/materials/{material_id}")
def get_material_asset(
    material_id: uuid.UUID,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    record = db.get(Material, material_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Material not found")
    return _file_response(request, record.file_path)
```

`backend/app/routers/public/__init__.py` (replace placeholder):

```python
from fastapi import APIRouter

from app.routers.public import assets

router = APIRouter()
router.include_router(assets.router)
```

- [x] **Step 4: Run the test to verify it passes**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_assets.py -v
```

Expected: PASS (5 passed). Run the full backend suite:

```
.\.venv\Scripts\python.exe -m pytest -v
```

Expected: PASS (all green).

- [x] **Step 5: Commit**

```bash
git add backend/app/routers/public
git commit -m "feat(backend): serve model and material assets publicly"
```

---

## Task 8: Product + Binding API

**Files:**
- Create: `backend/app/routers/admin/products.py`
- Create: `backend/app/routers/public/products.py`
- Modify: `backend/app/routers/admin/__init__.py` (include products router)
- Modify: `backend/app/routers/public/__init__.py` (include products router)
- Create: `backend/tests/test_products_api.py`

- [x] **Step 1: Write the failing test**

`backend/tests/test_products_api.py`:

```python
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
```

- [x] **Step 2: Run the test to verify it fails**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_products_api.py -v
```

Expected: FAIL �?404 (no products routers yet).

- [x] **Step 3: Write the product routers**

`backend/app/routers/admin/products.py`:

```python
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Material, Model, Product, ProductModelBinding
from app.schemas.product import (
    AdminProductOut,
    BindingIn,
    BindingOut,
    ProductCreate,
)

router = APIRouter(prefix="/products", tags=["admin products"])


def _get_product_or_404(db: Session, product_id: uuid.UUID) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def _binding_out(binding: ProductModelBinding) -> BindingOut:
    return BindingOut(
        product_id=binding.product_id,
        model_id=binding.model_id,
        material_ids=[uuid.UUID(m) for m in binding.material_order],
    )


@router.post("", response_model=AdminProductOut, status_code=201)
def create_product(
    payload: ProductCreate,
    db: Annotated[Session, Depends(get_db)],
):
    product = Product(name=payload.name)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("", response_model=list[AdminProductOut])
def list_products(db: Annotated[Session, Depends(get_db)]):
    products = db.scalars(select(Product).order_by(Product.created_at.desc())).all()
    bindings = db.scalars(select(ProductModelBinding)).all()
    by_product = {b.product_id: b for b in bindings}
    outs: list[AdminProductOut] = []
    for product in products:
        out = AdminProductOut.model_validate(product)
        binding = by_product.get(product.id)
        if binding is not None:
            out.binding = _binding_out(binding)
        outs.append(out)
    return outs


@router.put("/{product_id}/binding", response_model=BindingOut)
def upsert_binding(
    product_id: uuid.UUID,
    payload: BindingIn,
    db: Annotated[Session, Depends(get_db)],
):
    _get_product_or_404(db, product_id)
    if db.get(Model, payload.model_id) is None:
        raise HTTPException(status_code=404, detail="Model not found")
    for material_id in payload.material_ids:
        if db.get(Material, material_id) is None:
            raise HTTPException(status_code=404, detail="Material not found")
    binding = db.scalar(
        select(ProductModelBinding).where(ProductModelBinding.product_id == product_id)
    )
    material_order = [str(m) for m in payload.material_ids]
    if binding is None:
        binding = ProductModelBinding(
            product_id=product_id,
            model_id=payload.model_id,
            material_order=material_order,
        )
        db.add(binding)
    else:
        binding.model_id = payload.model_id
        binding.material_order = material_order
    db.commit()
    db.refresh(binding)
    return _binding_out(binding)
```

`backend/app/routers/public/products.py`:

```python
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models import Material, Model, Product, ProductModelBinding
from app.schemas.product import ProductDetailOut, PublicMaterialOut, PublicModelOut

router = APIRouter(tags=["public products"])


@router.get("/api/products/{product_id}", response_model=ProductDetailOut)
def get_product_detail(
    product_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    binding = db.scalar(
        select(ProductModelBinding).where(ProductModelBinding.product_id == product_id)
    )
    model_out = None
    materials_out: list[PublicMaterialOut] = []
    if binding is not None:
        model = db.get(Model, binding.model_id)
        if model is not None:
            model_out = PublicModelOut(
                id=model.id,
                name=model.name,
                asset_url=f"/api/assets/models/{model.id}",
            )
        for raw_id in binding.material_order:
            material = db.get(Material, uuid.UUID(raw_id))
            if material is not None:
                materials_out.append(
                    PublicMaterialOut(
                        id=material.id,
                        name=material.name,
                        asset_url=f"/api/assets/materials/{material.id}",
                    )
                )
    return ProductDetailOut(
        id=product.id,
        name=product.name,
        model=model_out,
        materials=materials_out,
    )
```

`backend/app/routers/admin/__init__.py` (replace):

```python
from fastapi import APIRouter, Depends

from app.core.auth import require_admin
from app.routers.admin import materials, models, products

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
router.include_router(models.router)
router.include_router(materials.router)
router.include_router(products.router)
```

`backend/app/routers/public/__init__.py` (replace):

```python
from fastapi import APIRouter

from app.routers.public import assets, products

router = APIRouter()
router.include_router(assets.router)
router.include_router(products.router)
```

- [x] **Step 4: Run the test to verify it passes**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_products_api.py -v
```

Expected: PASS (11 passed). Run the full backend suite:

```
.\.venv\Scripts\python.exe -m pytest -v
```

Expected: PASS (all green).

> **Deviation (build-time fixes, 3 plan defects):**
> 1. `create_product` declared `response_model=ProductOut`, but the test asserts `body["binding"] is None`; only `AdminProductOut` carries `binding`. Changed the POST route to `response_model=AdminProductOut` (and dropped the now-unused `ProductOut` import).
> 2. Test `test_bind_missing_model_404_and_binding_unchanged` sent a raw `uuid.UUID` in `json=` (httpx cannot serialize it �?`TypeError` before any request). Changed to `str(uuid.uuid4())`.
> 3. Test `test_bind_missing_material_404` sent a raw `uuid.UUID` in `json=` material_ids. Changed to `str(uuid.uuid4())`.

- [x] **Step 5: Commit**

```bash
git add backend/app/routers
git commit -m "feat(backend): add product CRUD and model/material binding API"
```

---

## Task 9: Backend Integration Sweep

**Files:**
- Create: `backend/tests/test_integration.py`

- [x] **Step 1: Write the end-to-end test**

`backend/tests/test_integration.py`:

```python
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
```

- [x] **Step 2: Run the test**

```
cd backend
.\.venv\Scripts\python.exe -m pytest tests/test_integration.py -v
```

Expected: PASS.

- [x] **Step 3: Run the complete backend suite and verify every task checkbox**

```
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

Expected: PASS �?full suite green. Confirm coverage of `tasks.md` items: 1.1�?.3 (T1), 2.1�?.4 (T2), 3.1�?.3 (T3 + T7), 4.1�?.3 (T5), 5.1�?.3 (T6), 6.1�?.3 (T8), 7.1 (T4), 7.2 (tests in T4–T9).

- [x] **Step 4: Commit**

```bash
git add backend/tests/test_integration.py
git commit -m "test(backend): add end-to-end upload-bind-read integration test"
```

---

## Task 10: Frontend Scaffold + API Client

**Files:**
- Create: `frontend/.env.local.example`
- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/next.config.ts`
- Create: `frontend/app/globals.css`
- Create: `frontend/app/layout.tsx`
- Create: `frontend/app/page.tsx`
- Create: `frontend/app/admin/layout.tsx`
- Create: `frontend/lib/api.ts`

- [x] **Step 1: Write the scaffold files**

`frontend/.env.local.example`:

```text
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_ADMIN_API_TOKEN=dev-admin-token
```

`frontend/package.json`:

```json
{
  "name": "unoshop-frontend",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  },
  "dependencies": {
    "next": "^15.1.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  },
  "devDependencies": {
    "@types/node": "^22.10.0",
    "@types/react": "^19.0.0",
    "@types/react-dom": "^19.0.0",
    "typescript": "^5.7.0"
  }
}
```

`frontend/tsconfig.json`:

```json
{
  "compilerOptions": {
    "target": "ES2017",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{ "name": "next" }],
    "paths": { "@/*": ["./*"] }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
```

`frontend/next.config.ts`:

```ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {};

export default nextConfig;
```

`frontend/app/globals.css`:

```css
body {
  font-family: system-ui, -apple-system, sans-serif;
  margin: 0;
  padding: 1rem;
  color: #1a1a1a;
}

nav {
  margin-bottom: 1.5rem;
  display: flex;
  gap: 1rem;
}

nav a {
  text-decoration: none;
  color: #0366d6;
  font-weight: 500;
}

h1 {
  font-size: 1.5rem;
}

.error {
  color: #b00020;
}

.upload-form {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.upload-form input[type="file"] {
  max-width: 280px;
}

.list {
  list-style: none;
  padding: 0;
}

.list li {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 0;
  border-bottom: 1px solid #eee;
  flex-wrap: wrap;
}

.thumb {
  width: 48px;
  height: 48px;
  object-fit: cover;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.materials {
  list-style: none;
  padding: 0;
}

.materials li {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.25rem 0;
}
```

`frontend/app/layout.tsx`:

```tsx
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = { title: "Unoshop Admin" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
```

`frontend/app/page.tsx`:

```tsx
import { redirect } from "next/navigation";

export default function Home() {
  redirect("/admin/models");
}
```

`frontend/app/admin/layout.tsx`:

```tsx
import Link from "next/link";

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return (
    <div>
      <nav>
        <Link href="/admin/models">Models</Link>
        <Link href="/admin/materials">Materials</Link>
        <Link href="/admin/products">Products</Link>
      </nav>
      <main>{children}</main>
    </div>
  );
}
```

`frontend/lib/api.ts`:

```ts
const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const ADMIN_TOKEN = process.env.NEXT_PUBLIC_ADMIN_API_TOKEN ?? "";

export type ModelOut = {
  id: string;
  name: string;
  description: string;
  tags: string[];
  file_path: string;
  original_filename: string;
  asset_url: string;
  created_at: string;
  updated_at: string;
};

export type MaterialOut = {
  id: string;
  name: string;
  description: string;
  tags: string[];
  texture_map: Record<string, string>;
  file_path: string;
  original_filename: string;
  asset_url: string;
  created_at: string;
  updated_at: string;
};

export type BindingOut = {
  product_id: string;
  model_id: string;
  material_ids: string[];
};

export type ProductOut = {
  id: string;
  name: string;
  created_at: string;
  updated_at: string;
  binding: BindingOut | null;
};

async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const isFormData = init.body instanceof FormData;
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(isFormData ? {} : { "Content-Type": "application/json" }),
      Authorization: `Bearer ${ADMIN_TOKEN}`,
      ...init.headers,
    },
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
    } catch {
      // non-JSON error body; keep statusText
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const assetUrl = (assetPath: string) => `${API_BASE}${assetPath}`;

export function listModels(): Promise<ModelOut[]> {
  return api("/api/admin/models");
}

export function createModel(
  file: File,
  name: string,
  description: string,
  tags: string[]
): Promise<ModelOut> {
  const form = new FormData();
  form.append("file", file);
  form.append("name", name);
  form.append("description", description);
  form.append("tags", JSON.stringify(tags));
  return api("/api/admin/models", { method: "POST", body: form });
}

export function updateModel(
  id: string,
  patch: { name?: string; description?: string; tags?: string[] }
): Promise<ModelOut> {
  return api(`/api/admin/models/${id}`, { method: "PATCH", body: JSON.stringify(patch) });
}

export function deleteModel(id: string): Promise<void> {
  return api(`/api/admin/models/${id}`, { method: "DELETE" });
}

export function listMaterials(): Promise<MaterialOut[]> {
  return api("/api/admin/materials");
}

export function createMaterial(
  file: File,
  name: string,
  description: string,
  tags: string[]
): Promise<MaterialOut> {
  const form = new FormData();
  form.append("file", file);
  form.append("name", name);
  form.append("description", description);
  form.append("tags", JSON.stringify(tags));
  return api("/api/admin/materials", { method: "POST", body: form });
}

export function updateMaterial(
  id: string,
  patch: { name?: string; description?: string; tags?: string[] }
): Promise<MaterialOut> {
  return api(`/api/admin/materials/${id}`, { method: "PATCH", body: JSON.stringify(patch) });
}

export function deleteMaterial(id: string): Promise<void> {
  return api(`/api/admin/materials/${id}`, { method: "DELETE" });
}

export function listProducts(): Promise<ProductOut[]> {
  return api("/api/admin/products");
}

export function createProduct(name: string): Promise<ProductOut> {
  return api("/api/admin/products", { method: "POST", body: JSON.stringify({ name }) });
}

export function saveBinding(
  productId: string,
  modelId: string,
  materialIds: string[]
): Promise<BindingOut> {
  return api(`/api/admin/products/${productId}/binding`, {
    method: "PUT",
    body: JSON.stringify({ model_id: modelId, material_ids: materialIds }),
  });
}
```

- [x] **Step 2: Install dependencies and verify the build**

```
cd frontend
npm install
npm run build
```

Expected: `npm run build` succeeds (route groups compile; pages land in Tasks 11�?3, so the build may fail on missing `page.tsx` files until then �?the `/admin/models` route group must exist before this build passes. To keep this task verifiable, create the three page files as minimal stubs now and replace them in Tasks 11�?3):

`frontend/app/admin/models/page.tsx` (stub, replaced in Task 11):

```tsx
export default function ModelsPage() {
  return <h1>Models</h1>;
}
```

`frontend/app/admin/materials/page.tsx` (stub, replaced in Task 12):

```tsx
export default function MaterialsPage() {
  return <h1>Materials</h1>;
}
```

`frontend/app/admin/products/page.tsx` (stub, replaced in Task 13):

```tsx
export default function ProductsPage() {
  return <h1>Products</h1>;
}
```

Re-run:

```
npm run build
```

Expected: PASS �?build succeeds with all routes compiled.

- [x] **Step 3: Commit**

```bash
git add frontend
git commit -m "feat(frontend): scaffold Next.js admin app with typed API client"
```

---

## Task 11: Models Admin Page

**Files:**
- Create: `frontend/components/edit-asset-form.tsx`
- Modify: `frontend/app/admin/models/page.tsx` (replace stub)

- [x] **Step 1: Write the shared edit form**

`frontend/components/edit-asset-form.tsx`:

```tsx
"use client";
import { useState } from "react";
import type { FormEvent } from "react";

export default function EditAssetForm({
  initial,
  onSave,
  onCancel,
}: {
  initial: { name: string; description: string; tags: string[] };
  onSave: (name: string, description: string, tags: string[]) => Promise<void>;
  onCancel: () => void;
}) {
  const [name, setName] = useState(initial.name);
  const [description, setDescription] = useState(initial.description);
  const [tags, setTags] = useState(initial.tags.join(", "));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await onSave(
        name,
        description,
        tags.split(",").map((t) => t.trim()).filter(Boolean)
      );
    } catch (err) {
      setError(String(err));
      setSaving(false);
    }
  }

  return (
    <form className="upload-form" onSubmit={submit}>
      <input value={name} onChange={(e) => setName(e.target.value)} required placeholder="Name" />
      <input value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Description" />
      <input value={tags} onChange={(e) => setTags(e.target.value)} placeholder="Tags (comma separated)" />
      <button type="submit" disabled={saving}>{saving ? "Saving..." : "Save"}</button>
      <button type="button" onClick={onCancel}>Cancel</button>
      {error && <span className="error">{error}</span>}
    </form>
  );
}
```

- [x] **Step 2: Write the models page**

`frontend/app/admin/models/page.tsx` (replace stub):

```tsx
"use client";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { assetUrl, createModel, deleteModel, listModels, updateModel, type ModelOut } from "@/lib/api";
import EditAssetForm from "@/components/edit-asset-form";

export default function ModelsPage() {
  const [models, setModels] = useState<ModelOut[]>([]);
  const [error, setError] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [tags, setTags] = useState("");
  const [uploading, setUploading] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setModels(await listModels());
  }, []);

  useEffect(() => {
    refresh().catch((e) => setError(String(e)));
  }, [refresh]);

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setError("");
    try {
      await createModel(
        file,
        name,
        description,
        tags.split(",").map((t) => t.trim()).filter(Boolean)
      );
      setFile(null);
      setName("");
      setDescription("");
      setTags("");
      await refresh();
    } catch (err) {
      setError(String(err));
    } finally {
      setUploading(false);
    }
  }

  async function onDelete(id: string) {
    if (!window.confirm("Delete this model and its stored file?")) return;
    try {
      await deleteModel(id);
      await refresh();
    } catch (err) {
      setError(String(err));
    }
  }

  return (
    <div>
      <h1>Models</h1>
      {error && <p className="error">{error}</p>}
      <form className="upload-form" onSubmit={onSubmit}>
        <input type="file" accept=".glb" required onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        <input placeholder="Name" required value={name} onChange={(e) => setName(e.target.value)} />
        <input placeholder="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
        <input placeholder="Tags (comma separated)" value={tags} onChange={(e) => setTags(e.target.value)} />
        <button type="submit" disabled={uploading}>{uploading ? "Uploading..." : "Upload GLB"}</button>
      </form>
      <ul className="list">
        {models.map((m) => (
          <li key={m.id}>
            {editingId === m.id ? (
              <EditAssetForm
                initial={{ name: m.name, description: m.description, tags: m.tags }}
                onCancel={() => setEditingId(null)}
                onSave={async (n, d, t) => {
                  await updateModel(m.id, { name: n, description: d, tags: t });
                  setEditingId(null);
                  await refresh();
                }}
              />
            ) : (
              <>
                <strong>{m.name}</strong>
                <span>{m.original_filename}</span>
                <span>{m.tags.join(", ")}</span>
                <a href={assetUrl(m.asset_url)} target="_blank" rel="noreferrer">File</a>
                <button onClick={() => setEditingId(m.id)}>Edit</button>
                <button onClick={() => onDelete(m.id)}>Delete</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
```

- [x] **Step 3: Verify the build**

```
cd frontend
npm run build
```

Expected: PASS.

- [x] **Step 4: Commit**

```bash
git add frontend/app/admin/models frontend/components/edit-asset-form.tsx
git commit -m "feat(frontend): add models admin page with upload, edit, and delete"
```

---

## Task 12: Materials Admin Page

**Files:**
- Modify: `frontend/app/admin/materials/page.tsx` (replace stub)

- [x] **Step 1: Write the materials page**

`frontend/app/admin/materials/page.tsx` (replace stub):

```tsx
"use client";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { assetUrl, createMaterial, deleteMaterial, listMaterials, updateMaterial, type MaterialOut } from "@/lib/api";
import EditAssetForm from "@/components/edit-asset-form";

export default function MaterialsPage() {
  const [materials, setMaterials] = useState<MaterialOut[]>([]);
  const [error, setError] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [tags, setTags] = useState("");
  const [uploading, setUploading] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setMaterials(await listMaterials());
  }, []);

  useEffect(() => {
    refresh().catch((e) => setError(String(e)));
  }, [refresh]);

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setError("");
    try {
      await createMaterial(
        file,
        name,
        description,
        tags.split(",").map((t) => t.trim()).filter(Boolean)
      );
      setFile(null);
      setName("");
      setDescription("");
      setTags("");
      await refresh();
    } catch (err) {
      setError(String(err));
    } finally {
      setUploading(false);
    }
  }

  async function onDelete(id: string) {
    if (!window.confirm("Delete this material and its stored file?")) return;
    try {
      await deleteMaterial(id);
      await refresh();
    } catch (err) {
      setError(String(err));
    }
  }

  return (
    <div>
      <h1>Materials</h1>
      {error && <p className="error">{error}</p>}
      <form className="upload-form" onSubmit={onSubmit}>
        <input type="file" accept=".png,.jpg,.jpeg,.webp" required onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        <input placeholder="Name" required value={name} onChange={(e) => setName(e.target.value)} />
        <input placeholder="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
        <input placeholder="Tags (comma separated)" value={tags} onChange={(e) => setTags(e.target.value)} />
        <button type="submit" disabled={uploading}>{uploading ? "Uploading..." : "Upload texture"}</button>
      </form>
      <ul className="list">
        {materials.map((m) => (
          <li key={m.id}>
            {editingId === m.id ? (
              <EditAssetForm
                initial={{ name: m.name, description: m.description, tags: m.tags }}
                onCancel={() => setEditingId(null)}
                onSave={async (n, d, t) => {
                  await updateMaterial(m.id, { name: n, description: d, tags: t });
                  setEditingId(null);
                  await refresh();
                }}
              />
            ) : (
              <>
                <img className="thumb" src={assetUrl(m.asset_url)} alt={m.name} />
                <strong>{m.name}</strong>
                <span>{m.original_filename}</span>
                <span>{m.tags.join(", ")}</span>
                <button onClick={() => setEditingId(m.id)}>Edit</button>
                <button onClick={() => onDelete(m.id)}>Delete</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
```

- [x] **Step 2: Verify the build**

```
cd frontend
npm run build
```

Expected: PASS.

- [x] **Step 3: Commit**

```bash
git add frontend/app/admin/materials
git commit -m "feat(frontend): add materials admin page with thumbnails"
```

---

## Task 13: Products Admin Page + Binding Editor

**Files:**
- Modify: `frontend/app/admin/products/page.tsx` (replace stub)

- [x] **Step 1: Write the products page with binding editor**

`frontend/app/admin/products/page.tsx` (replace stub):

```tsx
"use client";
import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { createProduct, listMaterials, listModels, listProducts, saveBinding, type MaterialOut, type ModelOut, type ProductOut } from "@/lib/api";

function BindingEditor({
  product,
  models,
  materials,
  onClose,
  onSaved,
}: {
  product: ProductOut;
  models: ModelOut[];
  materials: MaterialOut[];
  onClose: () => void;
  onSaved: () => Promise<void>;
}) {
  const [modelId, setModelId] = useState(product.binding?.model_id ?? "");
  const [ordered, setOrdered] = useState<string[]>(product.binding?.material_ids ?? []);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  function toggleMaterial(id: string) {
    setOrdered((prev) => (prev.includes(id) ? prev.filter((m) => m !== id) : [...prev, id]));
  }

  function moveMaterial(id: string, dir: -1 | 1) {
    setOrdered((prev) => {
      const i = prev.indexOf(id);
      const j = i + dir;
      if (i < 0 || j < 0 || j >= prev.length) return prev;
      const next = [...prev];
      [next[i], next[j]] = [next[j], next[i]];
      return next;
    });
  }

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      await saveBinding(product.id, modelId, ordered);
      await onSaved();
      onClose();
    } catch (err) {
      setError(String(err));
    } finally {
      setSaving(false);
    }
  }

  return (
    <form className="binding-form" onSubmit={submit}>
      <select value={modelId} onChange={(e) => setModelId(e.target.value)} required>
        <option value="" disabled>Select model</option>
        {models.map((m) => (
          <option key={m.id} value={m.id}>{m.name}</option>
        ))}
      </select>
      <ul className="materials">
        {materials.map((mat) => {
          const selected = ordered.includes(mat.id);
          const index = ordered.indexOf(mat.id);
          return (
            <li key={mat.id}>
              <label>
                <input type="checkbox" checked={selected} onChange={() => toggleMaterial(mat.id)} />
                {mat.name}
              </label>
              {selected && (
                <>
                  <button type="button" onClick={() => moveMaterial(mat.id, -1)} disabled={index === 0}>�?/button>
                  <button type="button" onClick={() => moveMaterial(mat.id, 1)} disabled={index === ordered.length - 1}>�?/button>
                </>
              )}
            </li>
          );
        })}
      </ul>
      <button type="submit" disabled={saving}>{saving ? "Saving..." : "Save binding"}</button>
      <button type="button" onClick={onClose}>Cancel</button>
      {error && <span className="error">{error}</span>}
    </form>
  );
}

export default function ProductsPage() {
  const [products, setProducts] = useState<ProductOut[]>([]);
  const [models, setModels] = useState<ModelOut[]>([]);
  const [materials, setMaterials] = useState<MaterialOut[]>([]);
  const [error, setError] = useState("");
  const [newName, setNewName] = useState("");
  const [editingId, setEditingId] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    const [p, m, mat] = await Promise.all([listProducts(), listModels(), listMaterials()]);
    setProducts(p);
    setModels(m);
    setMaterials(mat);
  }, []);

  useEffect(() => {
    refresh().catch((e) => setError(String(e)));
  }, [refresh]);

  async function onCreate(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError("");
    try {
      await createProduct(newName);
      setNewName("");
      await refresh();
    } catch (err) {
      setError(String(err));
    }
  }

  const modelName = (id: string) => models.find((m) => m.id === id)?.name ?? id;

  return (
    <div>
      <h1>Products</h1>
      {error && <p className="error">{error}</p>}
      <form className="upload-form" onSubmit={onCreate}>
        <input placeholder="New product name" required value={newName} onChange={(e) => setNewName(e.target.value)} />
        <button type="submit">Create product</button>
      </form>
      <ul className="list">
        {products.map((p) => (
          <li key={p.id}>
            {editingId === p.id ? (
              <BindingEditor
                product={p}
                models={models}
                materials={materials}
                onClose={() => setEditingId(null)}
                onSaved={refresh}
              />
            ) : (
              <>
                <strong>{p.name}</strong>
                <span>
                  {p.binding
                    ? `Bound: ${modelName(p.binding.model_id)} · ${p.binding.material_ids.length} material(s)`
                    : "Not bound"}
                </span>
                <button onClick={() => setEditingId(p.id)}>{p.binding ? "Edit binding" : "Set binding"}</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
```

- [x] **Step 2: Verify the build**

```
cd frontend
npm run build
```

Expected: PASS.

- [x] **Step 3: Commit**

```bash
git add frontend/app/admin/products
git commit -m "feat(frontend): add products admin page with binding editor"
```

---

## Task 14: End-to-End Verification

**Files:** none (verification only)

- [x] **Step 1: Run the full backend suite**

```
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

Expected: PASS �?all tests green.

- [x] **Step 2: Run the frontend build**

```
cd frontend
npm run build
```

Expected: PASS.

- [x] **Step 3: Manual end-to-end walkthrough**

Terminal 1 �?start the backend (default token `dev-admin-token`; copy `.env.example` to `.env` if you want a custom one):

```
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Terminal 2 �?start the frontend:

```
cd frontend
npm run dev
```

Then, at http://localhost:3000/admin/models:

1. Upload a `.glb` file with name/description/tags �?it appears in the list with metadata (spec scenario "Admin uploads a model via the UI"). Use the "File" link to confirm the asset streams from `/api/assets/models/{id}`.
2. Open `/admin/materials`, upload a `.png` �?thumbnail renders, appears in the list.
3. Open `/admin/products`, create a product, click "Set binding", pick a model, tick one or more materials, reorder with �?�? save �?the row shows "Bound: �?· N material(s)" (spec scenario "Admin edits a binding via the UI").
4. Verify public API with curl:

```
curl http://localhost:8000/api/products/<product-id>
```

Expected: JSON with `model` (name + asset_url) and ordered `materials` array.
5. Unauthenticated admin call rejected:

```
curl http://localhost:8000/api/admin/models
```

Expected: 401.

- [x] **Step 4: Final review against the spec**

Walk the three capability specs and confirm every scenario is implemented:

- `model-management`: upload/storage �?(T3/T5), unsupported format 400 �? CRUD �?(T5), delete removes file �?(T5), GLB magic bytes �?(T3), invalid magic 400 �?(T5), admin UI �?(T10–T13).
- `material-library`: upload/storage + asset URL �?(T6), oversized 400 �?(T3/T6), CRUD �?(T6), albedo texture_map �?(T6).
- `product-model-binding`: bind + rebind �?(T8), missing model/material/product 404 �?(T8), minimal product create �?(T8), public product API �?(T8/T7).

- [x] **Step 5: Commit any verification fixes**

If Step 1 or Step 2 surfaced failures, fix them in the relevant task files and commit:

```bash
git add backend frontend
git commit -m "fix: end-to-end verification fixes"
```

If everything is green and no fixes were needed, this step is skipped �?do not create an empty commit.

---

## Self-Review Notes

- **Spec coverage:** Every requirement/scenario in the three delta specs maps to at least one task (see Task �?OpenSpec Mapping table and Task 14 Step 4).
- **Placeholders:** No TBD/TODO steps; every code step contains complete file contents.
- **Type consistency:** `StorageService.save_model/save_material` signatures (content, filename, max_size_mb) match call sites in T5/T6; `_binding_out` material UUID coercion matches string-encoded `material_order` written in T8; `asset_url` naming consistent between backend schemas and frontend `lib/api.ts` types.
