## MODIFIED Requirements

### Requirement: GUI presents one generation summary

The GUI SHALL use the structured generation result to present the actual output path, generated-page count, and any warnings after generation completes. The summary SHALL provide actions to open the generated PPTX in its associated application or open its containing directory using the operating system. The summary SHALL initially appear centered in the usable work area of the display containing the main window, or within the fallback screen bounds when the work area cannot be determined.

#### Scenario: Generation summary appears on the active display

- **WHEN** generation succeeds and the main window is away from the center of its display
- **THEN** the summary SHALL be centered on that display, not on the main window
- **AND** its initial position SHALL account for its laid-out size, including any warnings, before it becomes visible

#### Scenario: Generation succeeds with warnings

- **WHEN** slides are generated but unmatched templates or unresolved placeholders remain
- **THEN** the GUI SHALL report completion together with those warnings instead of silently reporting unconditional success

#### Scenario: Open the saved output or its directory

- **WHEN** generation succeeds and the user selects an open action
- **THEN** the GUI SHALL send the saved path or its parent directory to the operating system according to the selected action

#### Scenario: Opening the saved output fails

- **WHEN** the operating system cannot open the file or directory
- **THEN** the GUI SHALL show an opening error and keep the successful completion, actual output path, and any generation warnings available
