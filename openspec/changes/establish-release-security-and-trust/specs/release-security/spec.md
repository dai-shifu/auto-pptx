## ADDED Requirements

### Requirement: Release artifacts receive a minimal security check

The workflow SHALL scan the exact executable once with current antivirus signatures and retain the result and locked dependency SBOM in CI artifacts. It SHALL produce and verify a GitHub build attestation for the formal executable. A detection, scan failure, invalid evidence or missing formal executable attestation SHALL block automatic draft upload. No detection SHALL NOT be represented as guaranteed safety.

#### Scenario: A trial build is requested

- **WHEN** a manual build passes functional and security checks
- **THEN** it SHALL retain a trial artifact and evidence without creating a Release

#### Scenario: A formal build is ready

- **WHEN** the exact executable passes scanning, evidence binding and provenance verification
- **THEN** the draft SHALL contain only the executable and SHA256 checksum
- **AND** manual Windows generation acceptance and publication remain required

### Requirement: Existing drafts are found reliably

The publisher SHALL paginate releases, match the exact tag, reject ambiguity and preserve existing notes, matching attachments and published releases.

#### Scenario: An existing draft is not returned by the tag endpoint

- **WHEN** a unique draft exists in the release list
- **THEN** it SHALL be reused
