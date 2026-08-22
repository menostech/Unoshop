# three-d-viewer Specification

## Purpose
TBD - created by archiving change preview-rendering-3d. Update Purpose after archive.
## Requirements
### Requirement: Real-time material switching
The system SHALL let the user switch between the product's selectable materials and update the rendered model's texture in real time without reloading the model.

#### Scenario: User selects another material
- **WHEN** a user clicks a material option in the viewer UI
- **THEN** the model's surface texture updates to the selected material immediately

#### Scenario: Selected material is highlighted
- **WHEN** a material option is active
- **THEN** the UI marks it as selected so the user knows the current material

