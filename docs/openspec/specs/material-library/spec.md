# material-library Specification

## Purpose
TBD - created by archiving change model-management-3d. Update Purpose after archive.
## Requirements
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

