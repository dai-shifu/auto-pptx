## MODIFIED Requirements

### Requirement: Fixed controls surround a resizable workspace

The GUI SHALL keep file selection and Sheet settings above the workspace and only the generation button and status below it. The GUI SHALL NOT provide a separate preflight report or share summary. At all supported window sizes, including the 1000×600 minimum where the display can accommodate it, these controls SHALL remain visible and usable while the middle workspace absorbs available height changes.

#### Scenario: Window is reduced to its minimum size

- **WHEN** the user reduces the window from its initial size to 1000×600 on a display that can accommodate it
- **THEN** file selection, Sheet settings, the generation button, and status remain visible, with no other bottom-bar action
- **AND** the workspace resizes without pushing those controls outside the window

#### Scenario: Window first opens

- **WHEN** the application starts
- **THEN** the initial window targets approximately 85% of the width and 92% of the height of the startup display's usable work area, without forcing maximization
- **AND** the application uses consistent window and display coordinates, without applying an additional DPI multiplier to those dimensions
- **AND** the full window including decorations fits inside that area; the 1000×600 minimum is preserved where it fits
- **AND** if work-area information is unavailable, the application uses screen bounds with room for window decorations and desktop controls
- **AND** the user can resize or maximize the window after startup

#### Scenario: Windows starts at a fractional display scale

- **WHEN** the application starts at an effective Windows display scale such as 110%, 125%, or 150%, and the usable work area can accommodate the supported layout
- **THEN** text follows the system scale without an additional application zoom
- **AND** file selection, Sheet settings, search controls, and the generation button remain readable and operable, and preview row text is not clipped vertically
- **AND** the window may grow beyond the target proportion within the work area to fit key controls; existing truncation and hover behavior for long preview cells remains unchanged
