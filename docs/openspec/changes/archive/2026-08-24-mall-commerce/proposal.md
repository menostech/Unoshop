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