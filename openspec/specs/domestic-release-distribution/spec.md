# domestic-release-distribution Specification

## Purpose
Define GitHub canonical releases and optional Math404 stable distribution.

## Requirements

### Requirement: GitHub is the canonical release source

GitHub Releases SHALL provide the canonical Windows executable and its checksum. Math404 SHALL act as a downstream stable-release distribution channel, not a separate source build or development repository.

#### Scenario: A stable package is distributed

- **WHEN** Math404 synchronizes a published stable release
- **THEN** its downloadable executable SHALL match the upstream release bytes and version
- **AND** a draft or prerelease SHALL NOT be treated as a stable release

### Requirement: Stable release notification requests central reconciliation

The notification workflow SHALL be disabled unless DISTRIBUTION_NOTIFY_ENABLED is true. It SHALL notify the fixed Math404 sync workflow on main only for a published non-draft, non-prerelease tag matching vX.Y.Z. It SHALL use a narrowly scoped dispatch credential from the protected distribution-notify environment and SHALL NOT require R2 credentials or execute release assets.

#### Scenario: A stable release is published and notifications are enabled

- **WHEN** the release event satisfies the stable-version and enablement conditions
- **THEN** the workflow SHALL request the central reconciliation
- **AND** transient failures SHALL receive bounded retries

#### Scenario: Notifications are disabled or the release is not stable

- **WHEN** the enablement or stable-release conditions are not met
- **THEN** the notification SHALL NOT dispatch a synchronization request

### Requirement: Distribution is independently verifiable and retryable

A successful dispatch SHALL NOT be treated as successful synchronization. Math404 synchronization SHALL be verified separately; a failed notification SHALL NOT revoke or rebuild a published release. Central scheduled reconciliation or manual dispatch SHALL allow recovery.

#### Scenario: Distribution is announced as available

- **WHEN** maintainers verify a mirrored download
- **THEN** they SHALL check that the actual version and executable checksum match the canonical release
- **AND** SHALL NOT claim verified domestic network access without a corresponding download test
