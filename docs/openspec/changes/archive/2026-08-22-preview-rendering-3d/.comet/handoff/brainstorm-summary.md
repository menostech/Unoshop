# Brainstorm Summary

- Change: preview-rendering-3d
- Date: 2026-08-21

## Confirmed Technical Approach

Next.js 15 (App Router) + React 19 + TypeScript frontend. The viewer is a `"use client"` component using React Three Fiber + Drei (`Canvas`, `useGLTF`, `OrbitControls`, `Environment`). The product detail page `/products/[id]` fetches the public API `/api/products/{id}` (no admin token) to obtain `model.asset_url` and `materials[{id,name,asset_url}]`, then loads the GLB and textures.

## Key Trade-offs and Risks

- Material switching: load the GLB once, then traverse the scene meshes and apply a shared `MeshStandardMaterial` whose `.map` is swapped on selection (needsUpdate=true) — avoids reloading the model. Risk: embedded GLB materials must be overridden by the shared layer; validate early against a sample GLB.
- Frontend coexistence: `frontend/` is shared with model-management-3d (admin UI at `/admin/*`). This change builds a self-contained superset — recreates the scaffold and includes the admin-UI structure, and extends `lib/api.ts` with a public `fetchProduct(id)`. Merge of the two branches later requires reconciling `package.json` deps and shared files (`app/layout.tsx`, `globals.css`, `lib/api.ts`).
- Albedo-only texture swap this phase (matches model-management-3d `texture_map.albedo`); auxiliary channels (normal/roughness) reserved.
- Viewer lives only on the product detail page; no list-page thumbnail preview.

## Testing Strategy

- WebGL canvas cannot be unit-tested in jsdom; the 3D render, orbit/zoom, and material swap are verified manually with a sample GLB + textures (loading / error / empty states).
- Testable parts (fetch logic, material option list UI, loading/error states) get component/unit tests.

## Spec Patches

None — open questions resolved to documented defaults (albedo-only, detail-page-only).
