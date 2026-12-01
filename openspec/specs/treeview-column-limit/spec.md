# treeview-column-limit Specification

## Purpose
Define a compact and readable Excel data preview for wide worksheets.
## Requirements
### Requirement: Treeview displays only the first 5 columns

The Treeview data preview SHALL display the first five available headers from the configured header row, plus the leading checkbox column. It SHALL additionally display the selected template column when that column exists outside the first five columns, as defined by `data-preview-columns`; mapping-column positions SHALL NOT add other preview columns.

#### Scenario: Headers have more than 5 columns

- **WHEN** headers are `[A, B, C, D, E, F, G, H]` and no additional template column is selected
- **THEN** the Treeview displays columns `[#, A, B, C, D, E]` (checkbox + 5 data columns)

#### Scenario: Headers have fewer than 5 columns

- **WHEN** headers are `[A, B, C]`
- **THEN** the Treeview displays columns `[#, A, B, C]` (checkbox + all available headers)

#### Scenario: Treeview refreshes when header row changes

- **WHEN** user changes the header row from 1 to 3
- **THEN** headers are re-read from the new header row and the Treeview displays the first five available columns, plus any selected template column outside them

#### Scenario: Template column is outside the first five columns

- **WHEN** headers are `[A, B, C, D, E, F, 模板]` and the selected template column is `模板`
- **THEN** the Treeview displays `[#, A, B, C, D, E, 模板]` without adding other mapping columns

### Requirement: Treeview column width is larger

The GUI SHALL allocate data-column widths within the Treeview's actual inner width after reserving the fixed 40px checkbox column. It SHALL use the rendered widths of headings and a bounded sample of cells from the loaded Sheet to estimate how much space each displayed data column needs. There SHALL be no fixed 200px cap. Width updates SHALL NOT change the displayed column set, stored text, or checked rows. User divider dragging SHALL NOT bypass automatic sizing.

#### Scenario: Wide preview includes short and long values

- **WHEN** the preview shows short values such as dates or identifiers alongside longer project names
- **THEN** short columns stay compact once their headings and sampled values fit
- **AND** longer columns can use the remaining budget, including widths over 200px when needed

#### Scenario: Six data columns in the minimum window size

- **WHEN** the preview contains five initial data columns and one appended template column at a window size of 1000×600
- **THEN** the checkbox and all six data columns fit beside the vertical scrollbar without horizontal scrolling
- **AND** clipped headings and cells remain available through the overflow tooltip

#### Scenario: Preview is resized or filtered

- **WHEN** the viewport width or search query changes without reloading the Sheet or changing which columns are previewed
- **THEN** resizing reuses the content-width measurements and does not rebuild the rows solely to change widths
- **AND** filtering at the same viewport width does not change column widths
- **AND** the checkbox remains 40px wide and checked rows and complete cell values are preserved
