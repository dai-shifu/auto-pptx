## Why

Keep formal Windows releases safe and simple without redundant security documents or repeated artifact uploads.

## What Changes

- Scan the exact executable once and keep the result in Actions logs.
- Attest only the formal executable and verify its provenance and scanned hash before draft upload.
- Reuse the same immutable build artifact, without a second artifact upload.
- Fix exact-tag draft lookup; preserve human acceptance and publication.
- Trial builds run the same scan without creating a Release.
