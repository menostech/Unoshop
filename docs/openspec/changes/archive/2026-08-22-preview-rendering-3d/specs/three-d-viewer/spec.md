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