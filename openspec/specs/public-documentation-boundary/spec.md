# public-documentation-boundary Specification

## Purpose
Define current public collaboration materials and local-only information.

## Requirements

### Requirement: Public documentation serves users and contributors

Public documentation SHALL describe current application features, example usage, source setup, tests, code conventions and contribution instructions. GitHub SHALL remain the development and contribution repository. Download descriptions SHALL reflect actual availability without claiming unverified channels.

#### Scenario: A contributor starts from the public repository

- **WHEN** a contributor reads the README
- **THEN** it SHALL link to contribution and development guidance

### Requirement: OpenSpec and shared agent guidance remain public

The repository SHALL retain current specifications, active change proposals, designs, tasks, historical archives and reviewed technical evidence. The root AGENTS.md SHALL provide shared project constraints.

#### Scenario: Completed work is archived

- **WHEN** a change is completed
- **THEN** applicable current requirements SHALL be synchronized before archiving the change
- **AND** archived technical evidence SHALL retain historical context rather than be treated as current requirements

### Requirement: Local maintainer material is excluded

Personal tool settings, credentials, local runtime configuration and private maintainer material SHALL remain outside public commits. Release descriptions SHALL contain user-facing package information rather than internal acceptance tasks. Generic documentation of the release and distribution workflows MAY remain public.

#### Scenario: The release draft is created

- **WHEN** the publisher creates a release draft
- **THEN** its body SHALL provide executable startup and checksum information without private maintainer instructions
