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