## 1. Backend User Accounts

- [x] 1.1 Add User model (email, password hash, role) and Pydantic schemas
- [x] 1.2 Implement register endpoint with password hashing (passlib/bcrypt)
- [x] 1.3 Implement login endpoint issuing JWT (PyJWT)
- [x] 1.4 Implement profile endpoint and auth dependency guard
- [x] 1.5 Add admin role dependency and seed script for initial admin user

## 2. Backend Product Catalog

- [x] 2.1 Add Product model (name, description, price, stock, published) and schemas
- [x] 2.2 Implement public product list API (published only)
- [x] 2.3 Implement product detail API including model asset URL and material list from binding

## 3. Backend Cart

- [x] 3.1 Add CartItem model and schemas
- [x] 3.2 Implement add-to-cart API (authenticated)
- [x] 3.3 Implement cart list/update-quantity/remove APIs

## 4. Backend Orders and Payment

- [x] 4.1 Add Order and OrderItem models with status enum (pending, paid, shipped, completed, cancelled)
- [x] 4.2 Implement checkout: create order from cart, deduct stock, empty cart (transactional)
- [x] 4.3 Implement simulated payment endpoint (pending → paid)
- [x] 4.4 Implement user order list/detail (own orders only)
- [x] 4.5 Implement admin order list and status transitions (paid → shipped → completed; cancel restores stock)

## 5. Frontend Commerce Pages

- [x] 5.1 Add auth context and register/login pages
- [x] 5.2 Add product catalog page and product detail page (embedding the 3D viewer route)
- [x] 5.3 Add cart page with quantity editing
- [x] 5.4 Add checkout flow and order confirmation
- [x] 5.5 Add user order list page
- [x] 5.6 Add admin dashboard pages: product management, order management, user management

## 6. Verification

- [x] 6.1 Backend tests: register/login, cart, checkout, stock conflict, pay, admin role 403
- [x] 6.2 End-to-end flow: register → browse → add to cart → checkout → pay → see order