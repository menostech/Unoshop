# product-catalog Specification

## Purpose
TBD - created by archiving change mall-commerce. Update Purpose after archive.
## Requirements
### Requirement: Public product catalog
The system SHALL expose a public product list and product detail API. Product records SHALL include name, description, price, stock, and references to the bound 3D model and material list from the model-management change.

#### Scenario: User browses product list
- **WHEN** any visitor requests the product list
- **THEN** the system returns published products with their basic fields

#### Scenario: User opens product detail
- **WHEN** a visitor requests a product detail page
- **THEN** the system returns the product fields plus its model asset URL and selectable material list

