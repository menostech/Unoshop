## 1. Frontend Project Setup

- [x] 1.1 Scaffold `frontend/` Next.js app (App Router, TypeScript)
- [x] 1.2 Add dependencies: three, @react-three/fiber, @react-three/drei
- [x] 1.3 Configure backend API base URL via environment variable

## 2. Product Detail Page

- [x] 2.1 Add product detail route (`/products/[id]`)
- [x] 2.2 Fetch product binding metadata (model URL + material list) from backend API
- [x] 2.3 Handle loading and error states for metadata fetch

## 3. 3D Viewer Component

- [x] 3.1 Implement viewer canvas with R3F Canvas, perspective camera, and Suspense boundary
- [x] 3.2 Load GLB/glTF via Drei useGLTF with asset URL
- [x] 3.3 Show loading progress (Drei useProgress) and error fallback
- [x] 3.4 Add OrbitControls with damping and clamp settings
- [x] 3.5 Add basic studio lighting (ambient + directional)
- [x] 3.6 Add WebGL support detection with fallback message

## 4. Material Switching

- [x] 4.1 Render material option list from product binding (one per material, named)
- [x] 4.2 Implement texture swap: replace model surface texture on selection with needsUpdate
- [x] 4.3 Highlight the active material option
- [x] 4.4 Hide switcher when the product has no selectable materials

## 5. Verification

> Verified in the verify phase (comet-verify): automated build + unit/component tests pass;
> 3D WebGL runtime requires manual browser smoke test (load/orbit/zoom/material-swap,
> error/empty states) against a sample GLB — tracked there, not in the build phase.
