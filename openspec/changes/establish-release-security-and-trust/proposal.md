## Why

Keep Windows releases simple and verifiable, and avoid creating duplicate drafts on retries.

## What Changes

- Generate one GitHub build attestation for the formal executable and verify it before draft upload.
- Reuse an existing draft by exact tag; preserve matching assets and published releases.
- Retain existing tests, startup checks, SHA256 and manual acceptance.
- Defer automated malware scanning and SBOM generation; do not add scanner dependencies or reports.
