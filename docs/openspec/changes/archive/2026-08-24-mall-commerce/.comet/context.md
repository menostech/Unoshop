# Comet Design Handoff

- Change: mall-commerce
- Phase: design
- Mode: compact
- Context hash: 614a6a5636b96a3ab52879cf811507b7a06ce0be14fd6dcd7b0b8f69bbc535db

Generated-by: comet-handoff.sh

OpenSpec remains the canonical capability spec. This handoff is a deterministic, source-traceable context pack, not an agent-authored summary.

## docs/openspec/changes/mall-commerce/proposal.md

- Source: docs/openspec/changes/mall-commerce/proposal.md
- Lines: 1-29
- SHA256: d8d4103656098fd58b4502dd46fc25031103a25f9a95cb838c6cf321e6632681

```md
## Why

The mall needs the commerce layer: users must be able to browse products, add them to a cart, place orders with simulated payment, and admins need to manage orders and user accounts. The 3D model/material and preview changes provide the product assets; this change makes the system a functioning store.

## What Changes

- Add product catalog: public product list and detail APIs on the FastAPI backend
- Add cart API (add, list, update, remove items) for logged-in users
- Add checkout flow: create order from cart, deduct stock, simulated payment marks the order paid
- Add order management: user order list/detail, admin order list and status transitions
- Add user accounts: register, login (JWT), profile, and admin role/permission enforcement
- Add frontend pages: product catalog/list, cart, checkout, order list, admin dashboard for orders and users

## Capabilities

### New Capabilities
- `product-catalog`: Public product listing and detail APIs with model/material references
- `shopping-cart`: Cart item CRUD for authenticated users
- `checkout-ordering`: Order creation, stock deduction, simulated payment, order status flow
- `user-accounts`: Registration, JWT auth, profile, admin role enforcement

### Modified Capabilities
<!-- No existing capabilities. Fresh repository. -->

## Impact

- Extends `backend/` FastAPI app with product, cart, order, user modules and JWT auth
- New database tables: users, products, cart_items, orders, order_items
- New `frontend/` pages and auth context (catalog, cart, checkout, orders, admin)
- Product records reference the model/material binding API from `model-management-3d`
```

## docs/openspec/changes/mall-commerce/design.md

- Source: docs/openspec/changes/mall-commerce/design.md
- Lines: 1-44
- SHA256: 503350c5f8a99604e409e26bc369acca6f147af6300de672dd4b9d5e35f9b716

```md
## Context

Fresh repository. The mall monorepo has `frontend/` (Next.js + R3F) and `backend/` (Python FastAPI). `model-management-3d` provides GLB/glTF models, material textures, and product binding; `preview-rendering-3d` provides the 3D viewer. This change adds the commerce layer: products, cart, orders with simulated payment, and user accounts with admin roles.

## Goals / Non-Goals

**Goals:**
- Public product catalog with list and detail APIs
- Authenticated cart and checkout producing orders
- Simulated payment flow that transitions order to paid
- Order lifecycle: pending → paid → shipped → completed, plus cancelled
- User registration/login with JWT and admin role enforcement on admin endpoints
- Frontend pages for catalog, cart, checkout, orders, and admin dashboard

**Non-Goals:**
- Real payment gateway integration
- Model/material upload and 3D rendering internals (other changes)
- Refunds, partial shipments, coupons, reviews
- Password reset flows, email verification, refresh-token rotation

## Decisions

- **JWT auth (PyJWT) with stateless access tokens**: simple, standard. Password hashing via `passlib[bcrypt]`. Admin role stored on the user record and enforced by a dependency guard on admin routes. Refresh tokens deferred to a later phase.
- **Simulated payment as an explicit order state transition**: `POST /api/orders/{id}/pay` with `simulate: true` moves the order to paid without an external gateway. This keeps the flow honest (order can be unpaid) while remaining fully testable. Alternative considered: auto-paying at checkout; rejected because it hides the payment boundary the commerce flow needs to exercise.
- **Stock deduction at order creation** inside a SQLAlchemy transaction: prevents overselling; stock is restored if the order is cancelled. Alternative: deduction at payment; rejected for simplicity, noted as a trade-off.
- **Cart as server-side table** (not localStorage): keeps cart consistent across devices and lets checkout create orders server-side. Alternative: localStorage cart; rejected because orders must be server-authoritative anyway.
- **Frontend auth via httpOnly cookie on the Next.js app**: Next.js API routes proxy to the FastAPI backend, keeping tokens out of JavaScript. Simpler alternative (client-side storage of JWT) documented in Risks.
- **Frontend state via React Context + SWR**: lightweight for MVP; no Redux needed.

## Risks / Trade-offs

- [httpOnly cookie proxying adds indirection] → Mitigation: a single `lib/api.ts` client abstracts backend calls; if it proves cumbersome, switch to client-side JWT storage later.
- [Stock deducted at order creation can hold stock for unpaid orders] → Mitigation: unpaid orders expire via a simple cron/background check or manual admin cancellation; documented behavior.
- [Simulated payment has no idempotency key] → Mitigation: client disables double-submit; server treats repeated pay calls on non-pending orders with 409.
- [JWT without refresh tokens means short expiry vs. poor UX] → Mitigation: 24h token for MVP, noted as follow-up.

## Migration Plan

- Fresh schema via SQLAlchemy `create_all` (dev mode); no existing data.
- Seed script creates an initial admin user (from env config) for first login.

## Open Questions

- Whether guest checkout is required; defaulting to authenticated-only checkout.
- Whether product pricing is a single price or variants; defaulting to single price per product.
```

## docs/openspec/changes/mall-commerce/tasks.md

- Source: docs/openspec/changes/mall-commerce/tasks.md
- Lines: 1-40
- SHA256: 9ed92ba60d9fb02cd0fb1d9d6573762d8ba9187041d90248168bdba520efb367

```md
## 1. Backend User Accounts

- [ ] 1.1 Add User model (email, password hash, role) and Pydantic schemas
- [ ] 1.2 Implement register endpoint with password hashing (passlib/bcrypt)
- [ ] 1.3 Implement login endpoint issuing JWT (PyJWT)
- [ ] 1.4 Implement profile endpoint and auth dependency guard
- [ ] 1.5 Add admin role dependency and seed script for initial admin user

## 2. Backend Product Catalog

- [ ] 2.1 Add Product model (name, description, price, stock, published) and schemas
- [ ] 2.2 Implement public product list API (published only)
- [ ] 2.3 Implement product detail API including model asset URL and material list from binding

## 3. Backend Cart

- [ ] 3.1 Add CartItem model and schemas
- [ ] 3.2 Implement add-to-cart API (authenticated)
- [ ] 3.3 Implement cart list/update-quantity/remove APIs

## 4. Backend Orders and Payment

- [ ] 4.1 Add Order and OrderItem models with status enum (pending, paid, shipped, completed, cancelled)
- [ ] 4.2 Implement checkout: create order from cart, deduct stock, empty cart (transactional)
- [ ] 4.3 Implement simulated payment endpoint (pending → paid)
- [ ] 4.4 Implement user order list/detail (own orders only)
- [ ] 4.5 Implement admin order list and status transitions (paid → shipped → completed; cancel restores stock)

## 5. Frontend Commerce Pages

- [ ] 5.1 Add auth context and register/login pages
- [ ] 5.2 Add product catalog page and product detail page (embedding the 3D viewer route)
- [ ] 5.3 Add cart page with quantity editing
- [ ] 5.4 Add checkout flow and order confirmation
- [ ] 5.5 Add user order list page
- [ ] 5.6 Add admin dashboard pages: product management, order management, user management

## 6. Verification

- [ ] 6.1 Backend tests: register/login, cart, checkout, stock conflict, pay, admin role 403
- [ ] 6.2 End-to-end flow: register → browse → add to cart → checkout → pay → see order
```

## docs/openspec/changes/mall-commerce/specs/checkout-ordering/spec.md

- Source: docs/openspec/changes/mall-commerce/specs/checkout-ordering/spec.md
- Lines: 1-37
- SHA256: baa1fdc931970e5be39f40e7af421a96b44484cc800e563569e54a08c79ff2f1

```md
## ADDED Requirements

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
```

## docs/openspec/changes/mall-commerce/specs/product-catalog/spec.md

- Source: docs/openspec/changes/mall-commerce/specs/product-catalog/spec.md
- Lines: 1-11
- SHA256: 1dae3305d9efbcae3a819d91030e15d101419da2b25637ad88632dede1ef5378

```md
## ADDED Requirements

### Requirement: Public product catalog
The system SHALL expose a public product list and product detail API. Product records SHALL include name, description, price, stock, and references to the bound 3D model and material list from the model-management change.

#### Scenario: User browses product list
- **WHEN** any visitor requests the product list
- **THEN** the system returns published products with their basic fields

#### Scenario: User opens product detail
- **WHEN** a visitor requests a product detail page
- **THEN** the system returns the product fields plus its model asset URL and selectable material list
```

## docs/openspec/changes/mall-commerce/specs/shopping-cart/spec.md

- Source: docs/openspec/changes/mall-commerce/specs/shopping-cart/spec.md
- Lines: 1-15
- SHA256: 84efb84036fdcaa5acb01948eadf5236b00c09f032215fccf7c5691595d8d6dc

```md
## ADDED Requirements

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
```

## docs/openspec/changes/mall-commerce/specs/user-accounts/spec.md

- Source: docs/openspec/changes/mall-commerce/specs/user-accounts/spec.md
- Lines: 1-26
- SHA256: 266f751ecffc7f15cf81a1ebca08fbc22dd2d463656e196596620a62083ba524

```md
## ADDED Requirements

### Requirement: User registration and authentication
The system SHALL support user registration and login with JWT tokens, and SHALL return the user's role with the authenticated profile.

#### Scenario: User registers
- **WHEN** a visitor registers with a unique email and password
- **THEN** the system creates a user with role customer and returns a session token

#### Scenario: User logs in
- **WHEN** a registered user logs in with correct credentials
- **THEN** the system returns a JWT and the user profile

#### Scenario: Wrong credentials rejected
- **WHEN** login credentials are incorrect
- **THEN** the system returns 401 and no token

### Requirement: Admin role enforcement
The system SHALL restrict admin endpoints (product management, order management, user management) to users with the admin role.

#### Scenario: Admin accesses admin endpoints
- **WHEN** an admin user calls an admin endpoint
- **THEN** the request succeeds

#### Scenario: Customer blocked from admin endpoints
- **WHEN** a customer user calls an admin endpoint
- **THEN** the system returns 403
```
