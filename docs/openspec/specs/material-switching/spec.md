# material-switching Specification

## Purpose
TBD - created by archiving change preview-rendering-3d. Update Purpose after archive.
## Requirements
### Requirement: Material selection from product binding
The system SHALL read the product's selectable material list from the product binding API and render each as a selectable option in the viewer.

#### Scenario: Product has multiple materials
- **WHEN** a product binding exposes two or more materials
- **THEN** the viewer shows one option per material with its name

#### Scenario: Product has no selectable materials
- **WHEN** a product binding has no materials
- **THEN** the viewer renders the model with its default material and hides the switcher

