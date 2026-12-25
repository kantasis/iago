# Implementation Plan: Flask Authentication and Stripe Payments

**Branch**: `001-flask-auth-payments` | **Date**: 2026-12-25 | **Spec**: [spec.md](./spec.md)

## Summary

Create a server-rendered Flask application for email/password accounts and one-time Stripe card checkout. Run Flask and PostgreSQL as separate Docker Compose services. Keep authentication and Stripe endpoints in their own blueprints, delegate business operations to focused service modules, and use shared Jinja templates with Bootstrap styling. Only signed Stripe events or authoritative Stripe state may confirm a payment.

## Technical Context

**Language/Version**: Python 3.12

**Primary Dependencies**: Flask 3.1, Flask-SQLAlchemy, Flask-Migrate, Flask-Login, Flask-WTF, Stripe Python SDK, psycopg 3, Gunicorn, pytest, Bootstrap 5.3.9

**Storage**: PostgreSQL in a dedicated Compose service; SQLAlchemy models and Alembic migrations

**Testing**: pytest; Flask test client, unit tests with mocked Stripe calls, PostgreSQL-backed integration tests, and Compose-driven acceptance checks

**Target Platform**: Linux containers run with Docker Compose; production WSGI server for the Flask service

**Project Type**: Single server-rendered web application

**Performance Goals**: No workload or latency target is specified; acceptance focuses on completion of the defined user journeys.

**Constraints**: One-time offering configured in Stripe; card payments only; email/password authentication; runtime-supplied secrets with no fallback credentials; PostgreSQL and Flask run in separate containers; no subscription, refunds, product catalog, or delayed payment methods in this release.

**Scale/Scope**: Initial single-instance application with one configured offering, authenticated account pages, and a small set of public/auth/payment routes. No production availability or scale target is specified.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate | Result |
|---|---|---|
| Simplicity and Readability | Use a single application with focused modules and avoid premature abstraction. | PASS |
| Specification-Driven Development | Design traces to the approved account, payment, and deployment requirements; no extra business features are introduced. | PASS |
| Testing and Quality | Define deterministic unit, integration, route-contract, and acceptance validation. | PASS |
| Security and Configuration | Require runtime credentials; validate inputs; hash passwords; protect forms and sessions; verify Stripe signatures; avoid leaking secrets. | PASS |
| Maintainability | Keep routes, services, persistence models, and templates distinct; justify added dependencies in research. | PASS |
| Governance | No constitution exception is required. | PASS |

No gate violations or unjustified complexity were identified.

## Project Structure

### Documentation (this feature)

```text
specs/001-flask-auth-payments/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    └── web.md
```

### Source Code (repository root)

```text
app/
├── __init__.py
├── config.py
├── extensions.py
├── models/
│   ├── __init__.py
│   ├── user.py
│   ├── payment.py
│   └── stripe_event.py
├── services/
│   ├── auth_service.py
│   └── payment_service.py
├── blueprints/
│   ├── main/
│   │   └── routes.py
│   ├── auth/
│   │   ├── forms.py
│   │   └── routes.py
│   └── stripe/
│       └── routes.py
├── templates/
│   ├── base.html
│   ├── main/
│   ├── auth/
│   └── stripe/
└── static/
    └── css/
        └── app.css
migrations/
tests/
├── unit/
├── integration/
└── contract/
compose.yaml
Dockerfile
.dockerignore
pyproject.toml
```

**Structure Decision**: Use one Flask project at the repository root. The application factory registers distinct main, authentication, and Stripe blueprints. Route handlers perform request/response work and call service functions; services own authentication and payment workflows; models own persisted state. Shared templates inherit from `base.html`.

## Phase 0: Outline & Research

Research decisions, rationale, and alternatives are recorded in [research.md](./research.md). There are no unresolved `NEEDS CLARIFICATION` items. The unspecified workload is treated as an initial single-instance deployment without an SLA, not as a requirement to add scale infrastructure.

## Phase 1: Design & Contracts

- [data-model.md](./data-model.md) defines account, payment, and webhook deduplication records, constraints, and payment state transitions.
- [contracts/web.md](./contracts/web.md) defines browser routes and the Stripe webhook behavior.
- [quickstart.md](./quickstart.md) defines local container startup and reproducible acceptance checks.

### Post-Design Constitution Check

| Principle | Design evidence | Result |
|---|---|---|
| Simplicity and Readability | One Flask application, three blueprints, two focused services, and no separate frontend project. | PASS |
| Specification-Driven Development | Included flows match the approved email/password, card checkout, shared templates, and Compose requirements. | PASS |
| Testing and Quality | Service, route, persistence, webhook, and Compose checks are specified in the quickstart. | PASS |
| Security and Configuration | CSRF protection applies to browser forms; the signed webhook uses raw request bytes; secrets are required at runtime; payment status is not inferred from a redirect; session cookies use secure production settings. | PASS |
| Maintainability | Schema constraints and migrations protect persisted data; external Stripe behavior is isolated behind the payment service. | PASS |
| Governance | No exception is required. | PASS |

No constitution violations remain after design.

## Complexity Tracking

No constitution violations; no complexity exception is required.
