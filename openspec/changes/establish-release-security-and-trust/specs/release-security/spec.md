## ADDED Requirements

### Requirement: Formal releases carry security evidence

The formal release workflow SHALL generate a locked dependency SBOM and hosted build attestations for the exact executable and SBOM. It SHALL verify those attestations and scan the exact executable with current antivirus signatures before draft upload. Detection, scan failure, missing evidence or mismatched hashes SHALL block draft creation or upload. A clean scan SHALL NOT be represented as a guarantee of safety.

#### Scenario: Scan fails

- **WHEN** the scanner detects malware or cannot complete a valid scan
- **THEN** no formal assets are uploaded to a draft

#### Scenario: Evidence matches

- **WHEN** all evidence and verified attestations correspond to the exact formal executable
- **THEN** the executable, checksum, dependency SBOM and scan report are eligible for draft upload
- **AND** manual Windows acceptance and publication remain required

### Requirement: Existing drafts are found reliably

The release publisher SHALL list and paginate releases visible to its authorized token, match the exact tag, reject ambiguous matches and preserve existing notes and matching attachments. Published releases SHALL remain unchanged.

#### Scenario: A draft is not discoverable by tag endpoint

- **WHEN** a unique draft appears in the release list
- **THEN** the publisher SHALL reuse it without creating another release
