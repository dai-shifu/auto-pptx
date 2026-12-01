# public-release-hygiene Specification

## Purpose
Keep the public project, examples and release evidence safe and reproducible.

## Requirements

### Requirement: Public source uses generic identities and examples
The public repository SHALL use generic organization-independent names and fabricated examples. Retained source files, filenames, configuration, user documentation, specifications, change archives, and verification records SHALL NOT contain the organization identifiers, business attachment names, actual project identifiers, private contact details, or machine-specific user paths identified during the release audit. Public license attribution, generic domain terms, and standard technical URLs SHALL remain permitted.

#### Scenario: Retained documentation is checked
- **WHEN** the current README, training documentation, specifications, and change archives are reviewed for public release
- **THEN** organization-specific references and actual business identifiers SHALL have been replaced with generic descriptions and fabricated values
- **AND** the current change's planning and verification documents SHALL NOT reproduce the sensitive original values

#### Scenario: Generator module is imported
- **WHEN** the GUI or automated tests import the generation workflow
- **THEN** they SHALL use `src.generator` and the existing generation interface
- **AND** no compatibility module with an organization-specific name SHALL be shipped

### Requirement: Shared agent guidance is the single project guidance document
The public repository SHALL contain a root `AGENTS.md` with applicable development guidance and SHALL NOT contain a root `CLAUDE.md`. Necessary and accurate guidance from the removed document SHALL be merged into `AGENTS.md` without retaining obsolete business examples.

#### Scenario: Contributor reads project guidance
- **WHEN** a contributor opens the public source root
- **THEN** `AGENTS.md` SHALL describe the current structure, development commands, and project conventions
- **AND** the guidance SHALL NOT depend on the removed document

### Requirement: Public content and release evidence are safe to share

The public repository SHALL exclude root runtime configuration, credentials, machine artifacts and personal settings. Public examples and fixtures SHALL be synthetic or reviewed. Technical verification records SHALL NOT disclose private input data or credentials.

#### Scenario: Public files are reviewed

- **WHEN** contributors add source, Office resources, screenshots or verification evidence
- **THEN** relevant file content, metadata, embedded resources and external links SHALL be reviewed for private information
- **AND** automated regression and fixture contract checks SHALL remain reproducible from tracked public resources
