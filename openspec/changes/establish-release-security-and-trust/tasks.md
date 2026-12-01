## Implementation

- [x] Implement exact binary scan, SBOM and hosted-build attestation steps.
- [x] Require scan evidence and match hashes before draft upload.
- [x] Fix paginated draft lookup and add regression tests.
- [x] Document verification and response procedure.
- [x] Confirm baseline PR regression CI and workflow lint ([run 46665461419](https://github.com/dai-shifu/auto-pptx/actions/runs/46665461419)); final follow-up requires rerun.
- [ ] Validate a future formal release end-to-end, including fresh ClamAV database, provenance, Windows acceptance and public mirror.
- [ ] Investigate v1.1.0 browser warning separately; do not retroactively claim scan or attestation.
