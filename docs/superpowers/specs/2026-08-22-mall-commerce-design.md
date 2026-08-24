---
comet_change: mall-commerce
role: technical-design
canonical_spec: openspec
archived-with: 2026-08-24-mall-commerce
status: final
---

# Design Doc: Mall Commerce (Full-Stack Store)

## Context

`model-management-3d` (archived) provides the backend asset + binding APIs (GLB/glTF models, material textures, product↔model↔material binding, asset serving, admin-token auth). `preview-rendering-3d` (archived, PR open) provides the public 3D viewer frontend (`/products/[id]`, `ProductViewer`, R3F). This change builds the **commerce layer** that turns the asset system into a functioning store: customer accounts, public catalog, server-side cart, checkout with simulated payment, order lifecycle, and admin role enforcement — on **both** backend and frontend. The worktree starts from the project skeleton, so this change builds a **self-contained superset** of the backend and frontend (including the sibling capabilities) so the branch is runnable on its own.

## Goals / Non-Goals

**Goals:**
- Customer registration/login with JWT; profile; admin role on user record.
- Public product catalog (list + detail) that returns name/description/price/stock plus the bound 3D model asset URL + material list.
- Authenticated server-side cart (add/list/update-qty/remove).
- Checkout: create order from cart, deduct stock transactionally, empty cart → `pending`.
- Simulated payment: `POST /orders/{id}/pay` (pending→paid), 409 on non-pending.
- Order lifecycle: pending→paid→shipped→completed, plus cancelled (restores stock).
- Frontend: auth context + login/register, catalog, product detail (embeds the 3D viewer), cart, checkout, order list, admin dashboard (products/orders/users).
- Testable: backend pytest suite + frontend vitest, plus an e2e flow.

**Non-Goals:** real payment gateway, refunds, partial shipments, coupons, reviews, password reset / email / refresh-token rotation, model/material upload internals.

## Decisions

### D1: Backend is a full superset
Build a complete `backend/` that contains the `model-management-3d` surface (models/materials/binding/assets, admin-token auth) **and** the commerce layer. Reuse `model-management-3d`'s patterns (SQLAlchemy models, Pydantic schemas, FastAPI routers, `get_current_admin` token dependency, `Storage`/asset serving). The commerce layer adds `get_current_user` (JWT) dependency and a `require_admin` role guard.

### D2: Customer JWT auth (PyJWT, stateless)
`passlib[bcrypt]` for password hashing; PyJWT access tokens (24h). Endpoints: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`. `get_current_user` dependency decodes the bearer token. Admin flag stored on the User row; `require_admin` guard returns 403 for non-admins.

### D3: Admin-token coexistence (do NOT rewire sibling)
The `model-management-3d` admin endpoints keep their existing `X-Admin-Token` / `NEXT_PUBLIC_ADMIN_API_TOKEN` mechanism unchanged (its frontend already uses it). The new **commerce** admin endpoints (`/api/admin/orders`, `/api/admin/users`, product publish toggles) use the JWT `require_admin` role guard instead. This avoids reworking the sibling frontend while giving commerce a proper role system.

### D4: Simulated payment as explicit state transition
`POST /api/orders/{id}/pay` with `{ "simulate": true }` moves pending→paid and records `paid_at`. Repeated pay on non-pending returns 409. No external gateway.

### D5: Stock deducted at order creation, inside a transaction
Checkout computes items, checks stock for each (409 if insufficient, cart left intact), deducts, creates Order + OrderItems, empties cart — all in one SQLAlchemy transaction. Cancel (admin or owner, while pending/paid) restores stock.

### D6: Server-side cart
`CartItem` table keyed by user; one row per (user, product) with quantity. Checkout reads the cart server-side. No localStorage cart.

### D7: Frontend superset + httpOnly cookie auth proxy
Build a complete `frontend/` that includes `preview-rendering-3d`'s admin UI + 3D viewer **and** the commerce pages. Auth uses an **httpOnly cookie** set by Next.js API routes (`/api/auth/*`) that proxy to the FastAPI backend; the JWT never reaches client JS. `lib/api.ts` gains a server-side fetcher used by the proxy routes, plus the existing public `fetchProduct` client fetcher. Commerce pages read the session cookie via the proxy.

> Alternative considered (rejected for now): client-side JWT storage in `lib/api.ts` — simpler but exposes the token to JS. Documented as a fallback if the cookie proxy proves cumbersome.

### D8: Frontend state
React Context for auth/session + SWR for data fetching. No Redux. Product detail page renders `<ProductViewer>` from `preview-rendering-3d` (reused verbatim) so the 3D preview is embedded in the store.

### D9: Public catalog integrates the binding API
`GET /api/products/{id}` returns the product fields plus `model: {id,name,asset_url}` and `materials:[{id,name,asset_url}]` sourced from the `model-management-3d` binding (via the existing product-binding query path). Catalog list returns published products only.

## API Surface (new this change)

```
POST /api/auth/register      {email,password}                       -> {token, user{id,email,role}}
POST /api/auth/login         {email,password}                       -> {token, user}
GET  /api/auth/me            (Bearer)                                -> {id,email,role}
GET  /api/products/          (public)                                -> [{id,name,price,stock}]
GET  /api/products/{id}      (public)                                -> {id,name,description,price,stock,model,materials[]}
POST /api/cart/items         (Bearer) {product_id,quantity}          -> cart item
GET  /api/cart/              (Bearer)                                -> {items:[...], total}
PATCH /api/cart/items/{id}   (Bearer) {quantity}                     -> updated item
DELETE /api/cart/items/{id}  (Bearer)                                -> removed
POST /api/orders/checkout    (Bearer)                                -> {order_id, status:pending}
POST /api/orders/{id}/pay    (Bearer) {simulate:true}                -> {status:paid, paid_at}
GET  /api/orders/            (Bearer)                                -> own orders
GET  /api/orders/{id}        (Bearer)                                -> own order detail
GET  /api/admin/orders       (Bearer, admin)                         -> all orders
POST /api/admin/orders/{id}/transition (Bearer, admin) {status}      -> updated
POST /api/admin/users/{id}/role      (Bearer, admin) {role}          -> updated
POST /api/admin/products/{id}/publish (Bearer, admin) {published}   -> updated
```
(Admin model/material endpoints from `model-management-3d` remain under their existing token auth.)

## Data Models (SQLAlchemy)

- `User`: id, email (unique), password_hash, role (`customer|admin`), created_at.
- `Product`: id, name, description, price (numeric), stock (int), published (bool), created_at. (Binding to model/material comes from `model-management-3d`'s `ProductBinding`.)
- `CartItem`: id, user_id (FK), product_id (FK), quantity.
- `Order`: id, user_id, status (`pending|paid|shipped|completed|cancelled`), total, created_at, paid_at, shipped_at, completed_at.
- `OrderItem`: id, order_id, product_id, quantity, unit_price.

## Backend Structure (under `backend/`)

```
app/
  main.py                      # FastAPI app, CORS, router include, create_all on startup
  core/
    security.py                # pwd hash, JWT create/decode
    deps.py                    # get_current_user (JWT), require_admin, get_current_admin (token)
  models/                      # User, Product, CartItem, Order, OrderItem (+ binding reused)
  schemas/                     # Pydantic schemas
  routers/
    auth.py                    # register/login/me
    products.py                # public list + detail (uses binding)
    cart.py                    # cart CRUD (auth)
    orders.py                  # checkout, pay, user list/detail
    admin.py                   # admin orders/users/products (role-guarded)
  db.py / database.py          # engine + SessionLocal
seed_admin.py                  # create initial admin from env
tests/                         # pytest: auth, cart, checkout, pay, admin 403
```

## Frontend Structure (under `frontend/`)

```
app/
  products/[id]/page.tsx       # REUSED from preview-rendering-3d (embeds ProductViewer)
  catalog/page.tsx             # new: product grid (public API)
  cart/page.tsx                # new: cart list + qty edit
  checkout/page.tsx            # new: checkout -> pay -> confirmation
  orders/page.tsx              # new: user order list
  login/page.tsx, register/page.tsx  # new
  admin/
    layout.tsx                 # REUSED (model/material) + new nav to orders/users/products
    orders/page.tsx, users/page.tsx, products/page.tsx  # new dashboards
  api/auth/[...]/route.ts      # httpOnly cookie proxy to backend
components/
  viewer/*                     # REUSED from preview-rendering-3d
  commerce/                    # CartView, CheckoutForm, OrderList, AdminOrderTable, etc.
lib/
  api.ts                       # public fetchProduct + server fetcher for proxy
  auth.ts / AuthContext.tsx    # session context (reads cookie)
tests/                         # vitest: auth context, cart/checkout components
```

## Testing Strategy

- **Backend (pytest):** register/login/profile; cart add/list/update/remove with 401 on unauth; checkout creates pending + deducts stock + empties cart; checkout 409 on insufficient stock; pay pending→paid; pay 409 on non-pending; user sees only own orders; admin 403 on customer; admin transitions statuses; cancel restores stock. Target parity with `model-management-3d`'s suite.
- **Frontend (vitest):** auth context (login sets cookie, logout clears), cart quantity math, checkout form submit, order list rendering. WebGL viewer is reused (already verified by `preview-rendering-3d`).
- **E2E (manual/integration):** register → browse → add to cart → checkout → pay → see order; admin ships/cancels.

## Risks / Trade-offs

- [Three branches share backend/ + frontend/] → each built as a self-contained superset; merging to `main` requires reconciling `backend/app/main.py`, `package.json`, `app/layout.tsx`, `globals.css`, `lib/api.ts`. Documented merge boundary.
- [httpOnly cookie proxy adds indirection] → single `lib/api.ts` server fetcher abstracts it; fallback to client JWT if cumbersome.
- [Stock held for unpaid orders] → unpaid orders can be admin-cancelled (restores stock); documented behavior.
- [Simulated pay lacks idempotency key] → client disables double-submit; server 409 on non-pending.
- [JWT 24h, no refresh] → acceptable for MVP; follow-up.

## Migration Plan

- Dev schema via `create_all` on startup. `seed_admin.py` creates the initial admin from env (`ADMIN_EMAIL`/`ADMIN_PASSWORD`).
- No existing data; fresh tables.

## Open Questions (resolved to defaults)

- Guest checkout: **authenticated-only** for this phase.
- Product pricing: **single price per product** (no variants).
