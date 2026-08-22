## Context

Fresh repository. The mall monorepo has `frontend/` (Next.js + React Three Fiber + Drei) and `backend/` (Python FastAPI). The `model-management-3d` change provides GLB/glTF model assets, material texture assets, and product binding data. This change builds the product detail 3D viewer on the frontend. No frontend code exists yet, so the viewer is the first consumer of the asset APIs.

## Goals / Non-Goals

**Goals:**
- Render a product's GLB/glTF model in a WebGL canvas on the product detail page
- Let users switch between selectable materials with real-time texture swap
- Provide orbit/zoom/pan inspection controls and basic studio lighting
- Handle loading, error, and empty states gracefully

**Non-Goals:**
- Model/material upload or admin management (change `model-management-3d`)
- Order, cart, payment, user auth (change `mall-commerce`)
- Advanced effects: HDR environment, baked lighting, shadows, animations, post-processing
- Server-side rendering of the 3D scene or thumbnails

## Decisions

- **Next.js App Router + TypeScript** as the frontend base: standard modern stack, works well with R3F. Viewer is a client component (`"use client"`) because WebGL requires the browser.
- **React Three Fiber + Drei** over raw three.js: declarative scene graph fits React, and Drei provides `useGLTF`, `OrbitControls`, and `Environment` out of the box.
- **`useGLTF` with the backend asset URL**: loads GLB/glTF over HTTP, cached by three.js loader. A `Suspense` boundary handles streaming; `useProgress` from Drei shows a loading indicator.
- **Material switching via texture map swap**: each selectable material is a texture image; on selection, the viewer replaces the model's map texture (and roughness/normal if provided) and triggers `material.needsUpdate = true`. For glTF models whose materials are embedded in the file, we overlay/override the mesh materials with a shared PBR material whose map is swapped. Alternatives considered: reloading the whole model per material (slow, no smooth transition), editing glTF material definitions client-side (fragile across exporters).
- **Client-side data fetching via fetch/SWR** for product binding metadata: viewer component receives product id, fetches model URL + material list, then loads assets. No separate API layer needed this phase.
- **Canvas sizing**: fixed aspect container with `ResizeObserver`, Drei `OrbitControls` with damping, default perspective camera.

## Risks / Trade-offs

- [glTF files with embedded materials may not visibly change when swapping texture maps] → Mitigation: viewer applies an override PBR material layer on all meshes; verify against a sample GLB with embedded materials early.
- [Large GLB files cause long load times] → Mitigation: `useProgress` loading UI, plus Drei `useGLTF` caching; backend can add compression later.
- [WebGL unavailable on some devices] → Mitigation: detect WebGL support and show a fallback message.
- [Texture swap requires proper UV mapping in source models] → Mitigation: document model requirements in the model-management change; sample models with known-good UVs for QA.

## Migration Plan

- No existing frontend to migrate; project scaffold is created in this change.
- API contract frozen by `model-management-3d`; if asset URL or binding shapes change, viewer adjusts in lockstep.

## Open Questions

- Whether material textures include auxiliary channels (normal/roughness) in this phase; default is albedo-only swap unless sample models require more.
- Whether the viewer belongs on the product detail page only, or also as a list-page thumbnail preview; defaulting to detail page only.