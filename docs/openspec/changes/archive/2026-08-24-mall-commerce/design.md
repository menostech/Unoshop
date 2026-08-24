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