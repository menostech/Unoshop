# checkout-ordering Specification

## Purpose
TBD - created by archiving change mall-commerce. Update Purpose after archive.
## Requirements
### Requirement: Checkout and order creation
The system SHALL let an authenticated user check out the cart, creating an order with order items, deducting stock, and transitioning the order to pending.

#### Scenario: Successful checkout
- **WHEN** an authenticated user checks out a non-empty cart
- **THEN** the system creates a pending order with the cart items, deducts stock, and empties the cart

#### Scenario: Insufficient stock at checkout
- **WHEN** an item's requested quantity exceeds available stock
- **THEN** the system rejects checkout with a 409 error and leaves the cart unchanged

### Requirement: Simulated payment
The system SHALL support a simulated payment call that transitions a pending order to paid without an external gateway.

#### Scenario: Order is paid via simulation
- **WHEN** the order owner calls pay with simulate=true on a pending order
- **THEN** the system marks the order paid and records the payment time

#### Scenario: Paying a non-pending order rejected
- **WHEN** pay is called on an order that is not pending
- **THEN** the system returns 409 and does not change the order state

### Requirement: Order lifecycle management
The system SHALL track order status (pending, paid, shipped, completed, cancelled), let users view their own orders, and let admins list all orders and transition statuses.

#### Scenario: User views their orders
- **WHEN** an authenticated user requests their order list
- **THEN** the system returns only that user's orders with items and status

#### Scenario: Admin ships an order
- **WHEN** an admin transitions a paid order to shipped
- **THEN** the order status becomes shipped

#### Scenario: Cancelling an order restores stock
- **WHEN** an order is cancelled while pending or paid
- **THEN** the system restores the deducted stock and marks the order cancelled

