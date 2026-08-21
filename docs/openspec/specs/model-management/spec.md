# model-management Specification

## Purpose
TBD - created by archiving change model-management-3d. Update Purpose after archive.
## Requirements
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

