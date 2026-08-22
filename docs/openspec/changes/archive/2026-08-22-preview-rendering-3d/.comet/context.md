# Comet Design Handoff

- Change: preview-rendering-3d
- Phase: design
- Mode: compact
- Context hash: 3dd3b997dac9b2141956eba5ba36770a284925b7183294ac5fc4c6fba4af576f

Generated-by: comet-handoff.sh

OpenSpec remains the canonical capability spec. This handoff is a deterministic, source-traceable context pack, not an agent-authored summary.

## docs/openspec/changes/preview-rendering-3d/proposal.md

- Source: docs/openspec/changes/preview-rendering-3d/proposal.md
- Lines: 1-27
- SHA256: 1053b87a7aca3b4a944e7213423e85376c6689d80a862ad69eecfa9c8beb5de7

```md
## Why

Products need an interactive 3D preview so users can inspect a model and switch between material options before purchasing. The backend model/material management change (`model-management-3d`) already exposes GLB/glTF models and material texture assets; this change builds the frontend viewer that renders them in real time.

## What Changes

- Add a product detail 3D viewer page in the Next.js frontend
- Load the product's GLB/glTF model from the backend asset API
- Render the model with React Three Fiber + Drei (WebGL)
- Let the user switch between the product's selectable materials with real-time texture swap
- Provide orbit/zoom camera controls and basic lighting for inspection
- Show a loading/error state while the model streams from the server

## Capabilities

### New Capabilities
- `three-d-viewer`: Product 3D viewer with model loading, rendering, and camera controls
- `material-switching`: Real-time material texture switching in the viewer

### Modified Capabilities
<!-- No existing capabilities. Fresh repository. -->

## Impact

- New `frontend/` Next.js project (app router, TypeScript)
- New dependencies: three, @react-three/fiber, @react-three/drei
- New product detail route with the viewer component
- Consumes model/material asset URLs and product binding API from `model-management-3d`
```

## docs/openspec/changes/preview-rendering-3d/design.md

- Source: docs/openspec/changes/preview-rendering-3d/design.md
- Lines: 1-42
- SHA256: 3c38d901e1caede43d21c0b2a22232141a0b7d2ea7da7c3a6f650e5dfe2b6575

```md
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
```

## docs/openspec/changes/preview-rendering-3d/tasks.md

- Source: docs/openspec/changes/preview-rendering-3d/tasks.md
- Lines: 1-31
- SHA256: f89647a3ef43d7e78319993ea9337fe927843ed3ac619bb1ccf05385ce0b2e6d

```md
## 1. Frontend Project Setup

- [ ] 1.1 Scaffold `frontend/` Next.js app (App Router, TypeScript)
- [ ] 1.2 Add dependencies: three, @react-three/fiber, @react-three/drei
- [ ] 1.3 Configure backend API base URL via environment variable

## 2. Product Detail Page

- [ ] 2.1 Add product detail route (`/products/[id]`)
- [ ] 2.2 Fetch product binding metadata (model URL + material list) from backend API
- [ ] 2.3 Handle loading and error states for metadata fetch

## 3. 3D Viewer Component

- [ ] 3.1 Implement viewer canvas with R3F Canvas, perspective camera, and Suspense boundary
- [ ] 3.2 Load GLB/glTF via Drei useGLTF with asset URL
- [ ] 3.3 Show loading progress (Drei useProgress) and error fallback
- [ ] 3.4 Add OrbitControls with damping and clamp settings
- [ ] 3.5 Add basic studio lighting (ambient + directional)
- [ ] 3.6 Add WebGL support detection with fallback message

## 4. Material Switching

- [ ] 4.1 Render material option list from product binding (one per material, named)
- [ ] 4.2 Implement texture swap: replace model surface texture on selection with needsUpdate
- [ ] 4.3 Highlight the active material option
- [ ] 4.4 Hide switcher when the product has no selectable materials

## 5. Verification

- [ ] 5.1 Test with a sample GLB + textures: load, orbit, zoom, material switch
- [ ] 5.2 Verify loading/error states (offline asset URL, invalid file)
```

## docs/openspec/changes/preview-rendering-3d/specs/material-switching/spec.md

- Source: docs/openspec/changes/preview-rendering-3d/specs/material-switching/spec.md
- Lines: 1-11
- SHA256: 36c3e3fd4a3486f6758d33b227d77f0bfef556a3a7d1172f7a7bd844e4b4ee30

```md
## ADDED Requirements

### Requirement: Material selection from product binding
The system SHALL read the product's selectable material list from the product binding API and render each as a selectable option in the viewer.

#### Scenario: Product has multiple materials
- **WHEN** a product binding exposes two or more materials
- **THEN** the viewer shows one option per material with its name

#### Scenario: Product has no selectable materials
- **WHEN** a product binding has no materials
- **THEN** the viewer renders the model with its default material and hides the switcher
```

## docs/openspec/changes/preview-rendering-3d/specs/three-d-viewer/spec.md

- Source: docs/openspec/changes/preview-rendering-3d/specs/three-d-viewer/spec.md
- Lines: 1-35
- SHA256: 5aaafcd59a22574541293ad8a544c30948c72a271b790bfd76b439b52087de3c

```md
## ADDED Requirements

### Requirement: Load and render product model
The system SHALL render a product's GLB/glTF model in a WebGL canvas on the product detail page, loading the model from the backend asset URL.

#### Scenario: Product page opens with a model
- **WHEN** a user opens a product detail page that has a bound model
- **THEN** the viewer loads the model from the backend and renders it in the canvas

#### Scenario: Model is still loading
- **WHEN** the model file is being downloaded
- **THEN** the viewer shows a loading indicator

#### Scenario: Model fails to load
- **WHEN** the asset URL is unreachable or the file is invalid
- **THEN** the viewer shows an error state instead of a blank canvas

### Requirement: Orbit and zoom inspection
The system SHALL provide orbit rotation, zoom, and pan controls for inspecting the model.

#### Scenario: User inspects the model
- **WHEN** a user drags the canvas, scrolls, or uses pinch gestures
- **THEN** the camera orbits, zooms, or pans smoothly around the model

## ADDED Requirements

### Requirement: Real-time material switching
The system SHALL let the user switch between the product's selectable materials and update the rendered model's texture in real time without reloading the model.

#### Scenario: User selects another material
- **WHEN** a user clicks a material option in the viewer UI
- **THEN** the model's surface texture updates to the selected material immediately

#### Scenario: Selected material is highlighted
- **WHEN** a material option is active
- **THEN** the UI marks it as selected so the user knows the current material
```
