# Iago Constitution
<!-- Example: Spec Constitution, TaskFlow Constitution, etc. -->

## Core Principles

### 1. Simplicity and Readability
- Prefer straightforward solutions over clever abstractions.
- Keep functions short and focused on a single responsibility.
- Avoid premature optimization and unnecessary dependencies.
- Introduce abstractions only when justified by actual requirements.

### 2. Specification-Driven Development

- Every new feature must have a specification before implementation.
- Requirements must include measurable acceptance criteria.
- Resolve ambiguities before implementation.
- Avoid implementing functionality outside the agreed specification.

### 3. Testing and Quality

- Every new behavior must have corresponding automated tests.
- Bug fixes must include regression tests where applicable.
- Tests must be deterministic and independently executable.
- All existing tests must pass before merging.

### 4. Security and Configuration

- Never hardcode secrets or credentials.
- Never supply default values for environment variables.
- Validate external inputs at system boundaries.
- Fail early with actionable errors without exposing sensitive information.

### 5. Maintainability

- Keep responsibilities and module boundaries clear.
- Justify new third-party dependencies.
- Document significant architectural decisions.
- Keep documentation synchronized with implementation.

### 6. Governance

## Governance

- All implementation plans must demonstrate compliance with the constitution.
- Exceptions must be explicitly justified and documented.
- Changes to the constitution must be versioned and reviewed.

**Version**: 0 | **Ratified**: 20261224 | **Last Amended**: 20261224


