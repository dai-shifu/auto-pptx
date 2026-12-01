# data-preview-columns Specification

## Purpose
Define which Excel columns appear in the GUI preview so template selection remains visible and understandable.
## Requirements
### Requirement: Data preview includes the selected template column

The GUI data preview SHALL display the first five Excel columns and SHALL additionally display the selected template column when that column exists outside the first five columns.

#### Scenario: Template column is outside the first five columns

- **WHEN** the headers are `[A, B, C, D, E, F, 模板]` and the selected template column is `模板`
- **THEN** the preview data columns are `[A, B, C, D, E, 模板]`

#### Scenario: Template column is already visible

- **WHEN** the headers are `[模板, A, B, C, D, E]` and the selected template column is `模板`
- **THEN** the preview data columns are `[模板, A, B, C, D]` without duplicating `模板`

#### Scenario: Template column is unavailable

- **WHEN** the selected template column is empty or is not present in the current Sheet headers
- **THEN** the preview displays only the first five available Excel columns

### Requirement: Template-column changes refresh the data preview

The GUI SHALL keep the displayed columns in sync with the template-column selection and SHALL preserve checked Excel rows. When the displayed columns do not change, the GUI SHALL leave the existing preview rows and vertical scroll position intact.

#### Scenario: User selects a different template column

- **WHEN** the user changes the template-column selection to a column outside the first five Excel columns
- **THEN** the newly selected template column appears in the preview and the existing checked rows remain checked

#### Scenario: Both template columns are already visible

- **WHEN** the user switches between two template columns within the first five Excel columns
- **THEN** the preview rows are not rebuilt, and the checked Excel rows and vertical scroll position do not change
