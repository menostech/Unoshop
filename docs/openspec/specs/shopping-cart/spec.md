# shopping-cart Specification

## Purpose
TBD - created by archiving change mall-commerce. Update Purpose after archive.
## Requirements
### Requirement: Shopping cart
The system SHALL allow authenticated users to add products to a cart, view cart contents with quantities, update quantities, and remove items.

#### Scenario: User adds a product to the cart
- **WHEN** an authenticated user adds a product to their cart
- **THEN** the cart contains the item with the requested quantity

#### Scenario: User updates cart quantity
- **WHEN** an authenticated user changes the quantity of a cart item
- **THEN** the system updates the quantity and returns the new total

#### Scenario: Unauthenticated cart access rejected
- **WHEN** a visitor tries to read or modify a cart without authentication
- **THEN** the system returns 401 and does not change any cart

