## ADDED Requirements

### Requirement: Formal executable has verifiable build provenance

The formal Windows build SHALL generate a GitHub build attestation for the exact executable. The draft job SHALL verify its repository, source tag, source commit and release workflow before upload. Existing checksum and functional validation requirements SHALL remain in effect. Failed provenance or checksum verification SHALL block automatic upload. Automated malware scanning and SBOM generation are deferred; build provenance SHALL NOT be represented as malware detection or Windows code signing.

#### Scenario: Formal build

- **WHEN** a formal executable passes existing functional checks and provenance verification
- **THEN** the draft SHALL contain the executable and checksum
- **AND** manual Windows generation acceptance and publication remain required

#### Scenario: Provenance verification fails

- **WHEN** verification of the formal executable fails
- **THEN** automatic draft upload SHALL be blocked

### Requirement: Existing drafts are found reliably

The publisher SHALL paginate releases, match the exact tag, reject ambiguity, preserve existing notes and matching attachments, and leave published releases unchanged.

#### Scenario: Existing draft

- **WHEN** a unique draft exists in the release list
- **THEN** the publisher SHALL reuse it
