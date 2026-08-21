# product-model-binding Specification

## Purpose
TBD - created by archiving change model-management-3d. Update Purpose after archive.
## Requirements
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

