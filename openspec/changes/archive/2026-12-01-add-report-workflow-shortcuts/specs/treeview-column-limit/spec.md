## MODIFIED Requirements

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
