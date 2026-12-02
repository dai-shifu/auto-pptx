## ADDED Requirements

### Requirement: Formal executable receives a minimal security check

The workflow SHALL scan the exact packaged executable with current antivirus signatures and log the scan result. It SHALL emit the scanned SHA256 only after a successful scan and unchanged bytes. The formal draft job SHALL reuse the original build artifact, verify its executable attestation and require the same scanned SHA256 before any release mutation. A detection, scan failure, missing or mismatched scanned hash or failed attestation SHALL block automatic upload. A clean scan SHALL NOT imply guaranteed safety. Public attachments SHALL remain the EXE and SHA256 checksum; no separate SBOM or scan report SHALL be generated.

#### Scenario: Trial build

- **WHEN** a manual build passes functional checks and the scan
- **THEN** it SHALL retain the original trial artifact without creating a Release

#### Scenario: Formal build

- **WHEN** scanning and provenance checks pass for the exact executable
- **THEN** the draft SHALL contain only the executable and checksum
- **AND** manual Windows generation acceptance and publication remain required

#### Scenario: Scan or hash check fails

- **WHEN** detection, scan failure, missing or mismatched scanned SHA256 occurs
- **THEN** automatic draft upload SHALL be blocked

### Requirement: Existing drafts are found reliably

The publisher SHALL paginate releases, match the exact tag, reject ambiguity, preserve existing notes and matching attachments, and leave published releases unchanged.

#### Scenario: Existing draft

- **WHEN** a unique draft exists in the release list
- **THEN** the publisher SHALL reuse it
