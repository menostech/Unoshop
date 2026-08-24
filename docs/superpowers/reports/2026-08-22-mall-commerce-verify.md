# Verification Report — mall-commerce (2026-08-22)

## Scope
Full-stack store built as a self-contained superset of both siblings:
- Reuses `model-management-3d` backend (models/materials/binding/assets + token-based admin).
- Reuses `preview-rendering-3d` frontend (admin UI + 3D viewer + public `fetchProduct`).
- Adds commerce layer on both sides (users/auth, catalog, cart, checkout+simulated payment, order lifecycle, JWT role-guarded admin).

## Test results
- **Backend**: `pytest` → **74 passed** (51 inherited sibling tests + 23 new commerce tests covering auth, products list/detail, cart CRUD+auth, checkout transactional stock-deduct+empty, 409 insufficient stock, pay 409 non-pending, order isolation, admin 403 on customer, admin transitions, cancel-restore-stock, role change, publish toggle).
- **Frontend**: `npx vitest run` → **16 passed** (pure-logic: `formatPrice`, `cartTotal` cart math).
- **Frontend typecheck**: `npx tsc --noEmit` → clean.
- **Frontend build**: `npm run build` → success, **20 routes** generated (Next.js 15.5.23).

## Key implementation decisions
- **Auth**: PyJWT access tokens (24h), bcrypt password hashing. JWT held in an **httpOnly cookie** set by Next.js proxy routes (`/api/auth/*`); client JS never sees the token. `AuthContext` (SWR) reads `/api/auth/me`.
- **Server-side data flow**: commerce pages are Server Components; mutations go through Server Actions that read the cookie via `getServerToken()` and call the backend server-side (`serverApi`). This keeps the JWT out of the browser.
- **Admin split**: commerce admin uses the JWT `require_admin` role guard (new endpoints under `/api/admin`). The sibling's model-binding admin keeps its token-based `X-Admin-Token` auth. Product listing for commerce uses a distinct JWT endpoint `GET /api/admin/commerce-products` to avoid clashing with the token-based `/api/admin/products`. Frontend admin UI is split: `/admin/products` (model bindings, token) vs `/admin/store` (commerce product publish, JWT).
- **Checkout**: single transaction — per-item stock check (409 leaves cart intact), stock deduction, order+items creation, cart emptied → `pending`. Simulated pay (`POST /orders/{id}/pay {simulate:true}`) moves `pending→paid`. Admin transitions `paid→shipped→completed`; cancel restores stock.
- **Money**: prices/totals are `Decimal` serialized as strings; frontend formats via `formatPrice`/`cartTotal`.

## Risks / limitations
- **3D viewer runtime**: the `ProductViewer` (R3F) is reused verbatim from `preview-rendering-3d` and was already verified there; not re-exercised in a headless browser here. Manual browser smoke test still recommended (needs WebGL).
- **R3F v8 / React 19 peer mismatch**: installed with `--legacy-peer-deps` + a `types/r3f-jsx.d.ts` type shim (compile-time only). Consider upgrading to `@react-three/fiber` v9 / `drei` v10 for full React 19 support before merge.
- **JWT dev secret**: `jwt_secret` defaults to a dev constant; must be overridden via env in any non-local deploy.
- **Simulated payment**: no idempotency key; client disables double-submit; backend 409 on non-pending.
- **Frontend component tests** limited to pure logic (CartView/AuthContext component tests would require mocking server actions / `next/headers`; deferred).

## Manual e2e (happy path)
1. `seed_admin.py` (or register) → create a user; promote via admin role endpoint if needed.
2. Register a customer at `/register`; log in at `/login`.
3. Browse `/catalog`; open a product `/products/[id]` (3D viewer loads); Add to cart.
4. `/cart` → update qty / remove; `/checkout` → Place Order & Pay.
5. `/orders` shows the paid order; `/orders/[id]` shows detail.
6. As admin: `/admin/orders` ship/complete/cancel; `/admin/store` toggle publish; `/admin/users` change role.

## Conclusion
All automated gates pass (backend 74, frontend 16 vitest, tsc clean, `next build` success). Change is ready for archive → merge → PR.
