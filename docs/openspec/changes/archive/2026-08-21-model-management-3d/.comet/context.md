# Comet Design Handoff

- Change: model-management-3d
- Phase: design
- Mode: compact
- Context hash: 9da2a6693c7e52604944436a8480f2ff732c3aaa8481ec1269dde6e010a762a2

Generated-by: comet-handoff.sh

OpenSpec remains the canonical capability spec. This handoff is a deterministic, source-traceable context pack, not an agent-authored summary.

## docs/openspec/changes/model-management-3d/proposal.md

- Source: docs/openspec/changes/model-management-3d/proposal.md
- Lines: 1-28
- SHA256: e92e9872d5f7d41f41c7075f45087e9ab115971caea912f941ed9e645be0b3d4

```md
## Why

The mall system needs a backend capability to manage 3D product models and their material textures. Admins currently have no way to ingest GLB/glTF models or attach material texture libraries, so products cannot be rendered in three.js or offered with selectable material options. This change delivers the model/material management foundation that the 3D preview and commerce flows depend on.

## What Changes

- Add a backend admin API to upload, store, and manage 3D model files (GLB/glTF)
- Add a material texture library where admins upload textures and name/tag them
- Add metadata CRUD for models and materials (name, description, tags, file references)
- Add association between products and (model, material list) so a product is bound to exactly one 3D model and one or more selectable materials
- Store uploaded files on local disk (per project config) and serve them back to the frontend

## Capabilities

### New Capabilities
- `model-management`: Admin CRUD of 3D model records, file upload/storage, and metadata
- `material-library`: Admin CRUD of material texture records and file upload/storage
- `product-model-binding`: Associating a product with one 3D model and a set of selectable materials

### Modified Capabilities
<!-- No existing capabilities. Fresh repository. -->

## Impact

- New backend service directory `backend/` with FastAPI
- New file storage area for uploaded models and textures
- New database tables: models, materials, product_model_bindings
- New admin-facing API endpoints under `/api/admin/...`
- Frontend 3D preview and commerce changes consume the model/material data exposed here
```

## docs/openspec/changes/model-management-3d/design.md

- Source: docs/openspec/changes/model-management-3d/design.md
- Lines: 1-40
- SHA256: f23fa989f1ae72d171299b384288223bfdc4f5f2f1f34a895f9865f830a0575b

```md
## Context

Fresh repository with no existing backend. The mall project uses a monorepo layout: `frontend/` (Next.js + React Three Fiber + Drei) and `backend/` (Python FastAPI). This change builds the model/material management backend that the 3D preview and commerce changes depend on. The frontend 3D preview needs to fetch a product's GLB/glTF model and its list of selectable material textures.

## Goals / Non-Goals

**Goals:**
- Provide admin CRUD APIs for 3D models and material textures
- Store uploaded GLB/glTF model files and texture images on local disk and serve them back
- Bind each product to exactly one 3D model and a set of selectable materials
- Keep the API schema stable so the frontend preview and commerce flows can consume it later

**Non-Goals:**
- Frontend 3D rendering (separate change: `preview-rendering-3d`)
- Order, payment, cart, user management (separate change: `mall-commerce`)
- Object storage or CDN; local disk storage is sufficient for this phase
- Server-side model format conversion (only GLB/glTF accepted)

## Decisions

- **FastAPI + SQLAlchemy + SQLite**: FastAPI gives typed request/response via Pydantic and automatic OpenAPI docs. SQLite keeps the MVP dependency-free and portable; a migration to PostgreSQL later only touches the connection string and model layer.
- **Local disk file storage** under `backend/storage/models/` and `backend/storage/materials/`: simplest approach for this phase. Files are referenced by stored relative paths and served via FastAPI static mounts. Alternatives considered: S3/TOS (requires credentials and setup, deferred), storing files as BLOBs in the DB (worse for large GLB files and serving).
- **Single `ProductModelBinding` join table**: product_id ↔ model_id ↔ ordered list of material ids. A product has exactly one model and one or more materials. Alternative considered: embedding the model inside the product record; rejected because models and materials are independently manageable entities.
- **UUID primary keys** for models, materials, and bindings: opaque URLs for uploaded assets and stable references across the three changes.
- **Admin auth gate**: a minimal bearer-token middleware for admin endpoints. Full user/role management is delegated to the `mall-commerce` change; this change only guards admin routes with a configured admin token so the API is not publicly writable.

## Risks / Trade-offs

- [Local disk storage does not scale horizontally] → Mitigation: storage access isolated behind a small storage service module so S3 can be swapped in later.
- [GLB files can be large, slowing uploads] → Mitigation: size limits and clear API errors; frontend preview change can add streaming/progressive loading.
- [Admin token is a single shared secret] → Mitigation: acceptable for MVP; `mall-commerce` replaces it with real user auth.
- [SQLite concurrency limits under admin + preview load] → Mitigation: acceptable for MVP scale; documented migration path to PostgreSQL.

## Migration Plan

- Fresh schema created on first startup via SQLAlchemy `create_all` (dev mode). No existing data to migrate.
- Rollback: not applicable before first release; once deployed, additive migrations only.

## Open Questions

- Whether material textures need to support multiple texture channels (albedo, normal, roughness) in this phase or just a single image per material. Defaulting to a single image per material unless the frontend preview change requires more.
```

## docs/openspec/changes/model-management-3d/tasks.md

- Source: docs/openspec/changes/model-management-3d/tasks.md
- Lines: 1-40
- SHA256: 51d6932425ec7c6fc7a1ee822e2cb7f5adc81281e53e43c505eb9b5619e5b970

```md
## 1. Backend Project Setup

- [ ] 1.1 Create `backend/` FastAPI project structure (app package, main entry, config)
- [ ] 1.2 Add dependencies: fastapi, uvicorn, sqlalchemy, pydantic, python-multipart, pytest
- [ ] 1.3 Configure SQLite database connection and SQLAlchemy engine/session

## 2. Data Models

- [ ] 2.1 Define Model record model (UUID, name, description, tags, file_path, created_at, updated_at)
- [ ] 2.2 Define Material record model (UUID, name, description, tags, file_path, created_at, updated_at)
- [ ] 2.3 Define ProductModelBinding model (product_id, model_id, ordered material ids)
- [ ] 2.4 Create tables on startup (create_all for dev) and Pydantic schemas for each entity

## 3. File Storage Service

- [ ] 3.1 Implement storage service module with local disk writes under storage/models and storage/materials
- [ ] 3.2 Implement file serving via FastAPI static mounts with UUID-based URLs
- [ ] 3.3 Enforce upload size limits and GLB/glTF (models) and image (materials) format checks

## 4. Model Management API

- [ ] 4.1 Implement POST /api/admin/models (multipart upload + metadata)
- [ ] 4.2 Implement GET list and GET by id for models
- [ ] 4.3 Implement PATCH and DELETE for model records (delete removes stored file)

## 5. Material Library API

- [ ] 5.1 Implement POST /api/admin/materials (multipart upload + metadata)
- [ ] 5.2 Implement GET list and GET by id for materials
- [ ] 5.3 Implement PATCH and DELETE for material records (delete removes stored file)

## 6. Product Binding API

- [ ] 6.1 Implement PUT /api/admin/products/{product_id}/binding (model id + ordered material ids)
- [ ] 6.2 Validate referenced model and material ids exist (404 on missing)
- [ ] 6.3 Expose binding via public product API for frontend consumption

## 7. Admin Auth Gate

- [ ] 7.1 Implement bearer-token middleware guarding /api/admin/* routes (configured admin token)
- [ ] 7.2 Add tests: upload success/failure, CRUD, binding validation, auth rejection
```

## docs/openspec/changes/model-management-3d/specs/material-library/spec.md

- Source: docs/openspec/changes/model-management-3d/specs/material-library/spec.md
- Lines: 1-25
- SHA256: 2c4949c1466ea5dc7b4bc6a614fe65ce61a638c52e36a26abb440b658ec28a6b

```md
## ADDED Requirements

### Requirement: Material upload and storage
The system SHALL accept admin uploads of material texture images, store them under the materials storage directory, and record the stored relative path, filename, name, and tags on the material record.

#### Scenario: Successful material upload
- **WHEN** an authenticated admin uploads a valid image file
- **THEN** the system stores the file, creates a material record with a UUID, and returns the material metadata including its asset URL

#### Scenario: Rejected oversized image
- **WHEN** an admin uploads an image exceeding the configured size limit
- **THEN** the system rejects the upload with a 400 error and does not create a record

### Requirement: Material library CRUD
The system SHALL allow admins to list, read, update, and delete material records. Material metadata SHALL include name, description, tags, file reference, and timestamps.

#### Scenario: Admin updates a material
- **WHEN** an authenticated admin updates a material's name or tags
- **THEN** the system updates the record and returns the updated metadata

### Requirement: Single texture image with reserved channel extension
The system SHALL store one texture image per material this phase, recorded under the `albedo` key in the material's `texture_map` field. Additional channels (normal, roughness) are reserved for future extension without schema changes.

#### Scenario: Material stores albedo texture
- **WHEN** an admin uploads a material texture image
- **THEN** the material record's texture_map contains the albedo file reference and the image is served at its asset URL
```

## docs/openspec/changes/model-management-3d/specs/model-management/spec.md

- Source: docs/openspec/changes/model-management-3d/specs/model-management/spec.md
- Lines: 1-44
- SHA256: 9b722b055571fc11ba74cba29697767e234fb61012e7ce85066a8d69c537df1a

```md
## ADDED Requirements

### Requirement: Model upload and storage
The system SHALL accept admin uploads of 3D model files in GLB or glTF format, store them under the models storage directory, and record the stored relative path and original filename on the model record.

#### Scenario: Successful model upload
- **WHEN** an authenticated admin uploads a valid GLB file
- **THEN** the system stores the file, creates a model record with a UUID, and returns the model metadata including its asset URL

#### Scenario: Rejected unsupported format
- **WHEN** an admin uploads a file with an extension other than .glb or .gltf
- **THEN** the system rejects the upload with a 400 error and does not create a record

### Requirement: Model metadata CRUD
The system SHALL allow admins to list, read, update, and delete model records. Model metadata SHALL include name, description, tags, file reference, and timestamps.

#### Scenario: Admin lists models
- **WHEN** an authenticated admin requests the model list
- **THEN** the system returns all model records with their metadata

#### Scenario: Admin deletes a model
- **WHEN** an authenticated admin deletes a model record
- **THEN** the system removes the record and its stored file from disk

### Requirement: Model file format constraint
The system SHALL accept only GLB files (glTF binary) this phase. glTF with external resources is a reserved future extension.

#### Scenario: GLB with valid magic bytes accepted
- **WHEN** an admin uploads a file with .glb extension and valid glTF magic bytes
- **THEN** the system stores the file and creates the model record

#### Scenario: File with valid extension but invalid magic bytes rejected
- **WHEN** an admin uploads a file with .glb extension but content that is not a GLB binary
- **THEN** the system rejects the upload with a 400 error

### Requirement: Admin management UI
The system SHALL provide an admin management UI in the frontend for listing, uploading, editing, and deleting models and materials, and for editing product bindings.

#### Scenario: Admin uploads a model via the UI
- **WHEN** an admin uses the management UI to upload a GLB file with metadata
- **THEN** the model appears in the UI list with its metadata

#### Scenario: Admin edits a binding via the UI
- **WHEN** an admin uses the product management page to set a product's model and material list
- **THEN** the binding is saved and visible in the product list
```

## docs/openspec/changes/model-management-3d/specs/product-model-binding/spec.md

- Source: docs/openspec/changes/model-management-3d/specs/product-model-binding/spec.md
- Lines: 1-22
- SHA256: e81031a0c132cfbab05a1e0cdb37627a45426aaa2be21cb55b6ca3c55161bbcc

```md
## ADDED Requirements

### Requirement: Product model and material binding
The system SHALL allow an admin to bind a product to exactly one 3D model and an ordered list of one or more selectable materials, and to update that binding later.

#### Scenario: Bind product to model and materials
- **WHEN** an authenticated admin assigns a product a model and a material list
- **THEN** the system creates or updates the product binding and exposes it via the product API

#### Scenario: Validate referenced assets exist
- **WHEN** an admin binds a product to a model id or material id that does not exist
- **THEN** the system rejects the request with a 404 error and does not change the binding

### Requirement: Minimal product record ownership
The system SHALL own a minimal Product table (id, name, timestamps) so bindings reference a real product record. The full product entity (price, stock, etc.) is extended by the mall-commerce change.

#### Scenario: Binding requires an existing product
- **WHEN** an admin binds a model and materials to a product id that does not exist
- **THEN** the system rejects the request with a 404 error

#### Scenario: Admin creates a minimal product
- **WHEN** an admin creates a product with a name via the admin product API
- **THEN** the system returns the product with an id and name
```
