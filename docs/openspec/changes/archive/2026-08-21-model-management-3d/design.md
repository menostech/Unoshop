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