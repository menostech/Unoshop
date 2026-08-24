---
change: mall-commerce
design-doc: docs/superpowers/specs/2026-08-22-mall-commerce-design.md
base-ref: 44f3bb5a53b6b00bd25a5a63ddd4a60042458a52
archived-with: 2026-08-24-mall-commerce
---

# Implementation Plan: mall-commerce

Self-contained superset of sibling branches `model-management-3d` (backend models/materials/binding/assets + admin-token auth) and `preview-rendering-3d` (frontend admin UI + 3D viewer + public fetchProduct) PLUS new commerce code.

## Backend (FastAPI + SQLAlchemy + PyJWT)

- [x] **Scaffold backend from sibling**
  - Copy `D:\projects\unoshop\.worktrees\model-management-3d\backend\` structure: `app/main.py`, `app/core/security.py`, `app/core/deps.py`, `app/models/`, `app/routers/`, `app/db.py`, `app/schemas/`, `tests/`, `requirements.txt`.
  - Verify admin-token auth (`get_current_admin`) is preserved.

- [x] **User model + security**
  - `app/models/user.py`: `User` (email unique, password_hash, role `customer|admin`) + Pydantic schemas `app/schemas/user.py`.
  - `app/core/security.py`: add bcrypt `hash_password`/`verify_password` and PyJWT `create_access_token`/`decode_access_token` (24h expiry).

- [x] **Auth dependencies**
  - `app/core/deps.py`: add `get_current_user` (JWT Bearer decode → User) and `require_admin` dependency (role guard, raise 403 for non-admin). Keep existing token-based admin dep.

- [x] **Auth router**
  - `app/routers/auth.py`: `POST /api/auth/register` (create role=customer, return JWT+user), `POST /api/auth/login` (verify bcrypt, return JWT+user), `GET /api/auth/me` (Bearer).

- [x] **Product model + schemas**
  - `app/models/product.py`: `Product` (name, description, price numeric, stock int, published bool) + schemas.
  - Reuse sibling binding models so detail returns model+assets+materials.

- [x] **Products router**
  - `app/routers/products.py`: `GET /api/products/` (published only, public), `GET /api/products/{id}` (public; fields + `model:{id,name,asset_url}` + `materials:[{id,name,asset_url}]` resolved via binding).

- [x] **Cart router**
  - `app/models/cart.py`: `CartItem` (user_id, product_id, quantity) + schemas.
  - `app/routers/cart.py` (Bearer): `POST /api/cart/items`, `GET /api/cart/`, `PATCH /api/cart/items/{id}`, `DELETE /api/cart/items/{id}`; return 401 when unauthenticated.

- [x] **Orders router (checkout/pay)**
  - `app/models/order.py`: `Order` (user_id, status enum pending|paid|shipped|completed|cancelled, total, paid_at, shipped_at, completed_at) + `OrderItem`.
  - `app/routers/orders.py` (Bearer): `POST /api/orders/checkout` (transactional: per-item stock check→409 if insufficient leaving cart, deduct stock, create order+items, empty cart→pending), `POST /api/orders/{id}/pay {simulate:true}` (pending→paid, record paid_at; 409 if not pending), `GET /api/orders/` (own only), `GET /api/orders/{id}` (own).

- [x] **Admin router**
  - `app/routers/admin.py` (Bearer + `require_admin`): `GET /api/admin/orders`, `POST /api/admin/orders/{id}/transition {status}` (paid→shipped→completed; cancel restores stock), `POST /api/admin/users/{id}/role {role}`, `POST /api/admin/products/{id}/publish {published}`.

- [x] **Bootstrap + wiring**
  - `app/seed_admin.py`: create initial admin from env `ADMIN_EMAIL`/`ADMIN_PASSWORD`.
  - Wire all routers + `create_all` in `app/main.py`; CORS allow frontend origin.

- [x] **Backend tests (pytest, mirror sibling scope)**
  - `tests/`: register/login/me; cart 401; checkout creates pending + deducts + empties; checkout 409 insufficient; pay 409 non-pending; user sees own orders only; admin 403 on customer; admin transitions; cancel restores stock.

## Frontend (Next.js 15 App Router + TS)

- [x] **Copy sibling frontend verbatim**
  - Copy `D:\projects\unoshop\.worktrees\preview-rendering-3d\frontend\` entirely (admin UI, `components/viewer`, `lib/api.ts` with public `fetchProduct`, `app/products/[id]/page.tsx`, `package.json`, vitest config, layout, globals).

- [x] **Auth layer**
  - `app/api/auth/[...]/route.ts`: proxy to backend, set httpOnly cookie.
  - `lib/api.ts`: add server fetcher for proxy; add `AuthContext` (React Context + SWR).
  - Pages `app/login/page.tsx`, `app/register/page.tsx`.

- [x] **Catalog + cart + checkout + orders**
  - `app/catalog/page.tsx`: public grid (fetch `/api/products/`).
  - `app/cart/page.tsx`: list items, edit qty, remove (AuthContext + server fetcher).
  - `app/checkout/page.tsx`: submit checkout→pay→confirmation.
  - `app/orders/page.tsx`: user order list.

- [x] **Admin dashboards**
  - `app/admin/orders`, `app/admin/users`, `app/admin/products` (role-guarded client-side); extend admin layout nav.

- [x] **Commerce components**
  - `components/commerce/*`: `CartView`, `CheckoutForm`, `OrderList`, `AdminOrderTable`, etc.

- [x] **Frontend tests (vitest)**
  - `AuthContext`, cart qty math, checkout submit, order list. (3D viewer already verified by sibling.)

## Verification
- Backend: `pytest` all pass.
- Frontend: `npm run build` + `npx vitest run` pass.
- Document e2e: register → browse → cart → checkout → pay → order.

## Self-Review
- **Spec coverage**: Auth (register/login/me), products public+detail with bindings, cart CRUD+auth, checkout/pay state machine, admin transitions + role/product publish — all 11 backend + 9 frontend task groups mapped to explicit files/routes.
- **TDD vs manual**: Backend is TDD (pytest written alongside routers, mirroring sibling test scope). Frontend is hybrid — component logic (cart math, checkout, auth context) covered by vitest; pages/build verified via `npm run build`. 3D viewer reused, not re-tested.
- **Reuse integrity**: Backend reuses sibling `models/materials/binding/assets` + admin-token auth; frontend reuses sibling admin UI + viewer + `fetchProduct` verbatim before adding commerce.
