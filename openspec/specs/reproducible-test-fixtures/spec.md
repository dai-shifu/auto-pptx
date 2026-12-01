# reproducible-test-fixtures Specification

## Purpose
Define deterministic, repository-owned PPTX and XLSX fixtures for repeatable regression testing.
## Requirements
### Requirement: Automated tests are self-contained
The automated test suite SHALL create or use repository-owned fixtures and SHALL NOT require mutable customer files under `docs/`.

#### Scenario: Repository is checked out without customer examples
- **WHEN** the full test suite runs in a clean checkout containing only tracked test resources
- **THEN** tests SHALL execute without missing-file or customer-Sheet-name failures

### Requirement: Fixture builders define the fixture contract
Generated XLSX and PPTX fixtures SHALL come from shared fixture builders that define their Sheet names, row values, slide count, template markers, and placeholders.

#### Scenario: PPTX fixture is generated
- **WHEN** the template fixture builder runs
- **THEN** the resulting presentation SHALL contain exactly the documented slides, markers, and placeholders used by the tests

#### Scenario: XLSX fixture is generated
- **WHEN** the workbook fixture builder runs
- **THEN** the resulting workbook SHALL contain the documented Sheet, headers, and data values used by the tests

### Requirement: Committed binary fixtures remain synchronized
If binary fixtures remain committed, the system SHALL verify their semantic contents against the shared fixture contract rather than comparing unstable ZIP bytes.

#### Scenario: Committed fixture drifts from its builder
- **WHEN** a committed fixture has an extra slide, changed marker, changed Sheet, or changed row value
- **THEN** the fixture consistency test SHALL fail with the mismatched semantic property

### Requirement: Full suite establishes the baseline
The change SHALL be considered complete only when the full pytest suite passes without tests being disabled solely because fixtures are unavailable.

#### Scenario: Stabilization work is complete
- **WHEN** `uv run --group dev pytest` is run after implementation
- **THEN** all tests SHALL pass and no test SHALL require an untracked file under `docs/`

### Requirement: Fixture examples are fabricated for public distribution
Shared fixture builders and committed binary fixtures SHALL use fabricated project identifiers and generic worksheet names rather than values copied from business attachments. The builders, dependent assertions, and committed fixture contents SHALL agree semantically after sanitization, while preserving the existing regression scenarios.

#### Scenario: Synthetic project rows are generated
- **WHEN** the shared workbook fixture builder creates the synthetic project worksheets
- **THEN** its example identifiers SHALL be `DEMO-001` and `DEMO-002`
- **AND** its detail worksheet SHALL be named `项目明细`
- **AND** the ordinary Excel reading and non-first-row-header scenarios SHALL remain testable; retired project-ID lookup is not a generation requirement

#### Scenario: Sanitized binary fixtures are verified
- **WHEN** fixture contract tests compare committed XLSX and PPTX files with the shared builders
- **THEN** semantic comparison SHALL pass using the fabricated values and generic names
- **AND** fixture data and document metadata SHALL NOT retain the business identifiers or private personal details identified during the release audit

### Requirement: Shared fixtures verify end-to-end generation results

Regression tests SHALL use shared fixtures to verify generated slide count and order, retained template markers, and representative replacements in text and tables. The suite SHALL cover empty row selection and an unknown worksheet as distinct errors without producing an output file.

#### Scenario: Selected data rows produce the final slides

- **WHEN** the end-to-end test generates a deck from known matching rows in the shared fixtures
- **THEN** it SHALL check that the output contains only the expected slides in ascending actual Excel row order and within-row template-name order, with their template markers and expected replacement values

#### Scenario: Generation is given an empty selection or an unknown worksheet

- **WHEN** a regression test attempts generation with no selected rows or an unknown worksheet
- **THEN** it SHALL check for the corresponding error and verify that no output file was created
