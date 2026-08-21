# Brainstorm Summary

- Change: model-management-3d
- Date: 2026-08-20

## Confirmed Technical Approach

- Backend: FastAPI + SQLAlchemy 2.0 + SQLite, module layout (core/models/schemas/routers/services)
- Admin UI: full management pages in `frontend/` Next.js admin route group (models, materials, product binding), consuming `/api/admin/*` with bearer token from env
- Data models: Model, Material, Product (minimal: id/name/created_at), ProductModelBinding (product_id, model_id, material order JSON)
- Material texture: single image now, `texture_map` JSON field reserved for future channels (albedo, normal, roughness)
- Model format: GLB only (glTF deferred); upload validation via extension + magic bytes
- Tags: JSON array field on Model/Material
- File storage: `storage/models/{uuid}.glb`, `storage/materials/{uuid}.img`; asset URLs use UUID
- Auth: bearer-token middleware guarding `/api/admin/*` (configured admin token)

## Key Trade-offs and Risks

- Local disk storage does not scale horizontally → storage service module isolates path for future S3 swap
- Large GLB uploads → size limit (100MB default) + clear API errors; frontend progress UI
- Single admin token → acceptable MVP; mall-commerce replaces with real user auth
- SQLite concurrency → acceptable MVP; documented PostgreSQL migration path
- Full admin UI adds frontend scope to this backend change → accepted by user for complete deliverable

## Testing Strategy

- pytest + FastAPI TestClient; temporary SQLite + tmp_path storage isolation
- Coverage: upload success/format rejection/CRUD/binding validation/auth 401-403

## Spec Patches

- model-management/spec.md: add admin management UI acceptance scenario
- material-library/spec.md: clarify single image + reserved texture_map extension
- product-model-binding/spec.md: clarify minimal Product table (id/name) owned here