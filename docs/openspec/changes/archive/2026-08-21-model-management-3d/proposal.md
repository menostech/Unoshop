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