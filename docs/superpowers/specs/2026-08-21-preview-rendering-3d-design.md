---
comet_change: preview-rendering-3d
role: technical-design
canonical_spec: openspec
archived-with: 2026-08-22-preview-rendering-3d
status: final
---

# Design Doc: Preview Rendering 3D (Frontend Viewer)

## Context

`model-management-3d` (archived) provides the backend asset APIs: GLB/glTF model files served at `/api/assets/models/{id}`, material texture images at `/api/assets/materials/{id}`, and the public product binding API `/api/products/{id}` returning `{ id, name, model: {id,name,asset_url}, materials: [{id,name,asset_url}] }`. This change builds the first consumer of those APIs: a public product-detail 3D viewer on the Next.js frontend. No frontend code exists yet in this worktree (it begins from the project skeleton).

Stakeholders: end users inspecting products before purchase; downstream, `mall-commerce` (cart/checkout) will embed or link to the same viewer.

## Goals / Non-Goals

**Goals:**
- Render a product's GLB model in a WebGL canvas on `/products/[id]`
- Switch between the product's selectable materials with a real-time texture swap (no model reload)
- Orbit / zoom / pan inspection with damping
- Studio-style basic lighting and graceful loading / error / empty states
- Self-contained `frontend/` that also carries the admin-UI scaffold from `model-management-3d` so the branch is runnable on its own

**Non-Goals:**
- Model/material upload or admin management (owned by `model-management-3d`)
- Cart, order, payment, user auth (owned by `mall-commerce`)
- HDR environment, shadows, post-processing, animations (reserved)
- Server-side rendering of the 3D scene or server-generated thumbnails
- Auxiliary texture channels (normal/roughness) — albedo-only this phase

## Decisions

### D1: Frontend base
Next.js 15 App Router + React 19 + TypeScript. The viewer is a client component (`"use client"`) because WebGL requires the browser.

### D2: Rendering library
React Three Fiber (declarative scene graph) + Drei (provides `OrbitControls`, `Environment`, `useGLTF`, `useProgress`). Chosen over raw three.js for React-idiomatic code and ready-made controls.

### D3: Model loading
Drei `useGLTF(asset_url)` loads the GLB over HTTP and caches it in the three.js loader cache. A React `Suspense` boundary around the model handles streaming; Drei `useProgress` drives a loading indicator. The asset URL is the public `/api/assets/models/{id}` — no auth.

### D4: Material switching (core mechanism)
After the GLB loads, traverse the loaded scene's meshes. Apply a single shared `MeshStandardMaterial` as an override layer on every mesh, with `.map` set to the currently selected material's albedo texture (loaded via three.js `TextureLoader` from the material's `asset_url`). On material selection:
- update the shared material's `.map` to the new texture
- set `material.needsUpdate = true`

This swaps the surface texture without reloading or re-parsing the GLB, giving a smooth transition. If the source GLB embeds its own materials, the override layer guarantees a visible change. (Validate against a sample GLB with embedded materials early.)

### D5: Data fetching
The product detail page fetches `/api/products/{id}` (public). No admin token is required. `lib/api.ts` gains a public `fetchProduct(id)` returning the `ProductDetailOut` shape. The admin-token client calls from `model-management-3d` remain for the `/admin/*` pages; the public viewer never uses the token.

### D6: Controls & lighting
`OrbitControls` with damping enabled, clamped zoom (min/max distance), and pan. Default perspective camera. Basic studio lighting: ambient + one directional light; Drei `Environment` with a preset for soft reflections (no HDR file needed).

### D7: Loading / error / empty states
- Loading: `useProgress` overlay while the GLB downloads.
- Error: catch load failure (unreachable URL or invalid file) and render an error panel instead of a blank canvas.
- Empty: if the product has no bound model, show a "no 3D model" message; if it has a model but no materials, render the model with its default material and hide the switcher.

### D8: Frontend coexistence (see Risks)
This change builds a **self-contained `frontend/` superset**: it recreates the App-Router scaffold and includes the admin-UI route group (`/admin/{models,materials,products}`) and `lib/api.ts` admin calls copied from `model-management-3d`, then adds the public viewer under `/products/[id]`. The viewer is additive (separate route group + `components/viewer/*`), minimizing overlap with the admin UI. Merging this branch with `model-management-3d` later requires reconciling `package.json` (three/r3f/drei deps), `app/layout.tsx`, `app/globals.css`, and `lib/api.ts`.

## API Surface (consumed, not owned)

```
GET /api/products/{id}   -> { id, name, model:{id,name,asset_url}, materials:[{id,name,asset_url}] }
GET /api/assets/models/{id}   -> GLB binary (model.asset_url target)
GET /api/assets/materials/{id} -> image (material.asset_url target)
```

No new backend endpoints are added in this change.

## Data Flow

```
Product detail page (/products/[id])
  └─ fetchProduct(id) -> /api/products/{id}
       └─ model.asset_url -> useGLTF -> scene meshes -> shared MeshStandardMaterial(.map = selected albedo)
       └─ materials[] -> TextureLoader(asset_url) per option
  User clicks material option -> swap shared material .map + needsUpdate
  OrbitControls / zoom / pan -> camera
```

## Component Structure

```
frontend/
├── app/
│   ├── layout.tsx                # root layout (reused from admin scaffold)
│   ├── page.tsx                  # redirect to /products or /admin (kept from scaffold)
│   ├── admin/                    # copied from model-management-3d (models/materials/products)
│   └── products/[id]/page.tsx    # server component shell; renders <ProductViewer>
├── components/
│   └── viewer/
│       ├── ProductViewer.tsx      # "use client"; orchestrates fetch + Canvas + controls
│       ├── ModelCanvas.tsx        # R3F Canvas, camera, lights, OrbitControls, Suspense
│       ├── ModelMesh.tsx          # useGLTF + shared-material override + texture swap
│       ├── MaterialSwitcher.tsx   # option list, highlights active, hidden when empty
│       └── LoadingError.tsx       # loading overlay + error/empty panels
└── lib/api.ts                     # fetchProduct(id) + existing admin calls
```

## Testing Strategy

- WebGL rendering, orbit/zoom, and texture swap are verified **manually** with a sample GLB and material textures (Scenario coverage in `tasks.md` 5.1 / 5.2).
- Unit/component tests cover the testable surfaces: `fetchProduct` (mocked fetch), `MaterialSwitcher` rendering + active highlight, and `LoadingError` states. The R3F canvas component is excluded from automated tests (jsdom has no WebGL).
- `npm run build` must pass (route groups compile, no type errors).

## Risks / Trade-offs

- [Embedded GLB materials may not visibly change on texture swap] → Mitigation: shared override material layer on all meshes; validate early with a sample GLB that has embedded materials.
- [Large GLB load times] → Mitigation: `useProgress` loading UI + `useGLTF` caching; backend can add compression later.
- [WebGL unavailable] → Mitigation: detect WebGL support, show fallback message.
- [Frontend merge conflict with `model-management-3d`] → Mitigation: additive route group + documented merge boundary (D8); reconcile shared files at branch merge.
- [Poor UV mapping in source models breaks texture swap] → Mitigation: document model requirements; use sample models with known-good UVs for QA.

## Migration Plan

- No existing frontend to migrate. The scaffold is created here.
- API contract is frozen by `model-management-3d`; if the asset URL or binding shape changes, the viewer adjusts in lockstep.

## Open Questions

- None blocking. Albedo-only swap and detail-page-only viewer are confirmed defaults for this phase.
