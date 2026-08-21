---
comet_change: model-management-3d
role: technical-design
canonical_spec: openspec
archived-with: 2026-08-21-model-management-3d
status: final
---

# Design Doc: Model Management 3D Backend

## Context

Fresh repository. The mall monorepo has `frontend/` (Next.js + React Three Fiber + Drei) and `backend/` (Python FastAPI). This change delivers the model/material management backend plus a full admin management UI, forming the foundation that `preview-rendering-3d` (3D viewer) and `mall-commerce` (orders, users) consume.

Stakeholders: admin users (upload/manage assets and bindings), frontend preview (reads assets), commerce (reads products).

## Goals / Non-Goals

**Goals:**
- Admin CRUD APIs for 3D models and material textures with local disk storage
- Product ↔ model ↔ materials binding (one model, ordered material list per product)
- Minimal Product table so binding has a real FK target before mall-commerce lands
- Full admin management UI in the Next.js frontend
- Stable API schema for downstream consumers

**Non-Goals:**
- 3D rendering, order/payment/user auth (other changes)
- Object storage/CDN, server-side format conversion
- glTF with external resources (GLB only)
- Multi-channel textures this phase (schema reserved)

## Decisions

### D1: FastAPI + SQLAlchemy 2.0 + SQLite
Typed Pydantic schemas and automatic OpenAPI docs; SQLite for zero-setup MVP. PostgreSQL migration later touches only connection string and model layer. `create_all` for dev schema.

### D2: Module layout in `backend/app/`
- `core/`: config (pydantic-settings), db (engine/session), auth (bearer dependency)
- `models/`: SQLAlchemy ORM models
- `schemas/`: Pydantic request/response models
- `routers/admin/`: models, materials, products, binding endpoints
- `routers/public/`: asset serving and product binding reads
- `services/storage.py`: storage service (path-safe writes, format validation, deletes)

### D3: Data model
- `Model`: id (UUID pk), name, description, tags (JSON array), file_path, original_filename, created_at, updated_at
- `Material`: id (UUID pk), name, description, tags (JSON array), texture_map (JSON; currently `{"albedo": "<path>"}`), file_path, original_filename, created_at, updated_at
- `Product`: id (UUID pk), name, created_at, updated_at — minimal table owned here; mall-commerce extends with price/stock/etc.
- `ProductModelBinding`: product_id (FK unique), model_id (FK), material_order (JSON array of material UUIDs)

The `texture_map` JSON on Material reserves future channels (normal, roughness) without schema migration.

### D4: File storage
- `backend/storage/models/{uuid}.glb` and `backend/storage/materials/{uuid}.<ext>` via storage service
- Asset URL: `/api/assets/models/{uuid}` and `/api/assets/materials/{uuid}` served by FastAPI (FileResponse), public read
- Storage service owns all path construction; swap point for future S3

### D5: Upload validation
- Models: `.glb` extension + magic bytes check (`glTF` ASCII prefix in binary header)
- Materials: `.png`/`.jpg`/`.jpeg`/`.webp` extension + PNG/JPEG magic bytes
- Size limit from config (default 100MB models, 10MB materials)

### D6: Admin auth gate
Bearer token dependency on `/api/admin/*`; token from env `ADMIN_API_TOKEN`. Mall-commerce replaces with real user auth.

### D7: Admin UI (frontend)
Next.js admin route group: `/admin/models`, `/admin/materials`, `/admin/products` (list + binding editor). Fetches via `lib/api.ts` client with bearer token from env. No auth UI (token from env only).

## API Surface

```
POST   /api/admin/models                    multipart: file + metadata → Model
GET    /api/admin/models                    → list
GET    /api/admin/models/{id}               → detail
PATCH  /api/admin/models/{id}               → update metadata
DELETE /api/admin/models/{id}               → delete record + file
POST   /api/admin/materials                 multipart: file + metadata → Material
GET    /api/admin/materials                 → list
GET    /api/admin/materials/{id}            → detail
PATCH  /api/admin/materials/{id}            → update metadata
DELETE /api/admin/materials/{id}            → delete record + file
PUT    /api/admin/products/{id}/binding     body: {model_id, material_ids[]} → binding
GET    /api/admin/products                  → minimal product list (for binding UI)
GET    /api/products/{id}                   public: product + model asset URL + materials
GET    /api/assets/models/{id}              public: file stream
GET    /api/assets/materials/{id}           public: file stream
```

## Data Flow

```
Admin UI ──▶ /api/admin/models (POST multipart)
                └─▶ storage service: validate → write storage/models/{uuid}.glb
                └─▶ DB: Model record (UUID, file_path, metadata)
Preview ◀── /api/products/{id} ── ProductModelBinding ──▶ model + material list
Asset ◀── /api/assets/models/{uuid} ──▶ FileResponse
```

## Risks / Trade-offs

- [Local disk storage does not scale horizontally] → storage service isolates access; S3 swap-in later
- [Large GLB uploads slow] → size limits + error messages; frontend progress indicator
- [Single admin bearer token] → acceptable MVP; replaced by mall-commerce user auth
- [SQLite concurrency] → acceptable MVP; documented PostgreSQL path
- [Binding to minimal Product table may drift from mall-commerce product model] → mall-commerce extends same table additively; binding API uses product UUID only

## Migration Plan

- Dev: `create_all` on startup; no existing data
- Production rollout: additive migrations once adopted; rollback not applicable pre-release

## Open Questions

- None blocking; texture channels and glTF support are reserved extensions, not decisions.
