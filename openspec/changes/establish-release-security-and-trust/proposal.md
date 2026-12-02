## Why

Keep the existing Windows release flow reliable while adding meaningful checks for executable integrity and safety.

## What Changes

- Scan the exact build once, export a dependency SBOM, and attest only the formal executable.
- Keep scan evidence and SBOM in Actions artifacts, and publish only the EXE and checksum.
- Fix exact-tag draft lookup; retain human acceptance and publication.
- Exercise scanning in manual trial builds without creating a Release.
