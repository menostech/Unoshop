## 1. Backend Project Setup

- [x] 1.1 Create `backend/` FastAPI project structure (app package, main entry, config)
- [x] 1.2 Add dependencies: fastapi, uvicorn, sqlalchemy, pydantic, python-multipart, pytest
- [x] 1.3 Configure SQLite database connection and SQLAlchemy engine/session

## 2. Data Models

- [x] 2.1 Define Model record model (UUID, name, description, tags, file_path, created_at, updated_at)
- [x] 2.2 Define Material record model (UUID, name, description, tags, file_path, created_at, updated_at)
- [x] 2.3 Define ProductModelBinding model (product_id, model_id, ordered material ids)
- [x] 2.4 Create tables on startup (create_all for dev) and Pydantic schemas for each entity

## 3. File Storage Service

- [x] 3.1 Implement storage service module with local disk writes under storage/models and storage/materials
- [x] 3.2 Implement file serving via FastAPI static mounts with UUID-based URLs
- [x] 3.3 Enforce upload size limits and GLB/glTF (models) and image (materials) format checks

## 4. Model Management API

- [x] 4.1 Implement POST /api/admin/models (multipart upload + metadata)
- [x] 4.2 Implement GET list and GET by id for models
- [x] 4.3 Implement PATCH and DELETE for model records (delete removes stored file)

## 5. Material Library API

- [x] 5.1 Implement POST /api/admin/materials (multipart upload + metadata)
- [x] 5.2 Implement GET list and GET by id for materials
- [x] 5.3 Implement PATCH and DELETE for material records (delete removes stored file)

## 6. Product Binding API

- [x] 6.1 Implement PUT /api/admin/products/{product_id}/binding (model id + ordered material ids)
- [x] 6.2 Validate referenced model and material ids exist (404 on missing)
- [x] 6.3 Expose binding via public product API for frontend consumption

## 7. Admin Auth Gate

- [x] 7.1 Implement bearer-token middleware guarding /api/admin/* routes (configured admin token)
- [x] 7.2 Add tests: upload success/failure, CRUD, binding validation, auth rejection
