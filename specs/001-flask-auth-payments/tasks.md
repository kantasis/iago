---

description: "Implementation tasks for Flask Authentication and Stripe Payments"
---

# Tasks: Flask Authentication and Stripe Payments

**Input**: [Design documents](./)

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Tests**: Tests are included because the project constitution requires automated tests for every new behavior.

**Organization**: Tasks are grouped by user story so each increment has a defined goal and acceptance check.

## Format

Every task uses `- [ ] T### [P?] [Story?] Description with file path`. `[P]` marks work that can proceed in parallel; `[US#]` links a task to its user story.

## Phase 1: Setup

**Purpose**: Initialize the Python project and container configuration.

- [X] T001 [P] Define Python 3.12 package metadata, runtime dependencies, and pytest configuration in `pyproject.toml`.
- [X] T002 [P] Create the non-root Gunicorn application image and exclude local secrets, caches, and test artifacts from its build context in `Dockerfile` and `.dockerignore`.
- [X] T003 [P] Define separate `web` and `db` services, require `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, and application runtime configuration without defaults, and configure PostgreSQL health/readiness and a persistent database volume in `compose.yaml`.

---

## Phase 2: Foundational

**Purpose**: Build the shared Flask app and test foundation required by every story.

- [X] T004 Implement the app factory, require `SECRET_KEY`, `DATABASE_URL`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, and `STRIPE_PRICE_ID` without fallback values, initialize extensions and CSRF protection, set secure production session-cookie settings, and register blueprints in `app/__init__.py`, `app/config.py`, `app/extensions.py`, `app/blueprints/main/__init__.py`, `app/blueprints/auth/__init__.py`, and `app/blueprints/stripe/__init__.py`.
- [X] T005 Configure app and PostgreSQL test fixtures without fallback connection credentials in `tests/conftest.py`.

**Checkpoint**: Setup and foundational tasks must be complete before user-story work begins.

---

## Phase 3: User Story 1 - Create an account and sign in (Priority: P1) — MVP

**Goal**: Allow a visitor to register, sign in, view their protected account page, and sign out safely.

**Independent Test**: Against the Compose PostgreSQL service, register a new account, authenticate, view the account page, sign out, and verify protected access is denied. Confirm duplicate registration and invalid credentials do not create an account or authenticated session.

### Tests for User Story 1

- [X] T006 [P] [US1] Add unit tests for email normalization, password hashing, duplicate registration, and credential verification in `tests/unit/test_auth_service.py`; verify the tests fail before implementation.
- [X] T007 [P] [US1] Add route contract and PostgreSQL persistence tests for registration, sign-in/out, CSRF rejection, protected account access, safe errors, and unique email enforcement in `tests/contract/test_auth_routes.py` and `tests/integration/test_user_persistence.py`; verify the tests fail before implementation.

### Implementation for User Story 1

- [X] T008 [US1] Create the User model and initial migration in `app/models/user.py`, `app/models/__init__.py`, and `migrations/versions/0001_create_user.py`; follow the canonical definitions in `data-model.md` for `User.id`, `User.email`, `User.password_hash`, `User.created_at`, and `User.updated_at`.
- [X] T009 [US1] Implement account creation, normalized-email lookup, password hashing, and credential verification in `app/services/auth_service.py`.
- [X] T010 [US1] Implement registration and sign-in form validation in `app/blueprints/auth/forms.py`.
- [X] T011 [US1] Implement registration, sign-in, and POST sign-out routes that call the auth service in `app/blueprints/auth/routes.py`.
- [X] T012 [US1] Implement the authenticated account route and user-scoped account lookup in `app/blueprints/main/routes.py`.
- [X] T013 [US1] Create the shared base, registration, sign-in, and account templates with header/navigation/footer and focused application CSS in `app/templates/base.html`, `app/templates/auth/register.html`, `app/templates/auth/login.html`, `app/templates/main/account.html`, and `app/static/css/app.css`.

**Checkpoint**: The account lifecycle works independently with PostgreSQL and all auth route/unit tests pass.

---

## Phase 4: User Story 2 - Make a payment (Priority: P2)

**Goal**: Let an authenticated user start card-only Stripe checkout and see only provider-confirmed payment outcomes.

**Independent Test**: With a signed-in test user and Stripe test configuration, start checkout, verify the server-selected offering is used, then exercise same-session retry after `payment_intent.payment_failed`, paid `checkout.session.completed`, provider-verified unpaid `checkout.session.expired`, duplicate delivery, and stale events after success. Confirm redirects alone never mark payment successful.

### Tests for User Story 2

- [X] T014 [P] [US2] Add payment-service unit tests for card-only Checkout Session creation, configured Price usage, idempotency, `payment_intent.payment_failed` remaining retryable while its session is open, a same-session retry reaching success, paid `checkout.session.completed`, and stale failure or expiration not regressing success in `tests/unit/test_payment_service.py`; verify the tests fail before implementation.
- [X] T015 [P] [US2] Add route contract and PostgreSQL persistence tests for authenticated checkout, tampered amount rejection, return-page pending state, webhook signature validation, duplicate events, `checkout.session.expired` becoming canceled only after provider verification confirms unpaid and expired, transactional event persistence, and payment constraints in `tests/contract/test_stripe_routes.py` and `tests/integration/test_payment_persistence.py`; verify the tests fail before implementation.

### Implementation for User Story 2

- [X] T016 [US2] Create Payment and StripeEvent models and their migration in `app/models/payment.py`, `app/models/stripe_event.py`, `app/models/__init__.py`, and `migrations/versions/0002_create_payments_and_stripe_events.py`; follow `data-model.md` canonical definitions for `Payment.id`, `Payment.user_id`, `Payment.stripe_checkout_session_id`, `Payment.stripe_payment_intent_id`, `Payment.amount_minor`, `Payment.currency`, `Payment.status`, `Payment.created_at`, `Payment.updated_at`, `StripeEvent.id`, `StripeEvent.stripe_event_id`, `StripeEvent.event_type`, and `StripeEvent.processed_at`.
- [X] T017 [US2] Implement server-side Checkout Session creation, provider idempotency, signed-event processing for retryable `payment_intent.payment_failed`, paid `checkout.session.completed`, and provider-verified unpaid/expired `checkout.session.expired`, duplicate-event handling, and stale-event protection for `succeeded` payments in `app/services/payment_service.py`.
- [X] T018 [US2] Implement authenticated checkout, success/cancel return, and raw-body Stripe webhook routes in `app/blueprints/stripe/routes.py`; verify the Stripe signature before passing supported events to the payment service.
- [X] T019 [US2] Add Stripe return/status templates, show a failed card attempt as retryable while its Checkout Session remains open, and display only the current authenticated user's payment history in `app/templates/stripe/success.html`, `app/templates/stripe/cancel.html`, and `app/templates/main/account.html`.

**Checkpoint**: Checkout, same-session retries, provider-verified expiration, signed webhook processing, duplicate delivery, stale-event precedence, and all payment-state tests pass without trusting browser return parameters.

---

## Phase 5: User Story 3 - Use the application as a coherent, deployable service (Priority: P3)

**Goal**: Provide a runnable Compose application and consistent responsive Bootstrap layout across public, auth, account, and payment pages.

**Independent Test**: Start the complete stack using the quickstart, verify Flask and PostgreSQL are separate healthy services, then visit the landing, authentication, account, and payment pages and confirm their shared navigation/footer and Bootstrap styling.

### Tests for User Story 3

- [X] T020 [P] [US3] Add rendered-page contract tests asserting shared navigation, footer, and responsive layout hooks across public, auth, account, and payment pages in `tests/contract/test_shared_layout.py`; verify the tests fail before the layout implementation.
- [X] T021 [P] [US3] Add a Compose acceptance script that validates configuration, waits for database health, starts the app, checks its HTTP route, and tears down containers without deleting the data volume in `tests/integration/test_compose_stack.sh`.

### Implementation for User Story 3

- [X] T022 [P] [US3] Implement the public landing route and page using the shared template in `app/blueprints/main/routes.py` and `app/templates/main/home.html`.
- [X] T023 [P] [US3] Apply Bootstrap 5.3.9 with pinned Subresource Integrity in the shared base template and complete responsive page styling in `app/templates/base.html` and `app/static/css/app.css`.
- [X] T024 [US3] Document required configuration, Compose startup, account flow, Stripe CLI forwarding, and test commands in `README.md`.

**Checkpoint**: The complete stack starts from documented configuration, and all rendered pages share the requested Bootstrap layout.

---

## Phase 6: Polish & Cross-Cutting Validation

**Purpose**: Verify the full implementation against the approved end-to-end guide.

- [ ] T025 Execute every account, payment, webhook, and Compose scenario in `specs/001-flask-auth-payments/quickstart.md` and resolve any failures in the corresponding source or test files.

---

## Dependencies & Execution Order

### Phase Dependencies

```mermaid
graph TD
    Setup["Phase 1: Setup"] --> Foundation["Phase 2: Foundational"]
    Foundation --> US1["Phase 3: US1 account MVP"]
    US1 --> US2["Phase 4: US2 payments"]
    US2 --> US3["Phase 5: US3 presentation and deployment"]
    US3 --> Polish["Phase 6: Polish"]
```

### User Story Dependencies

- **US1 (P1)**: Starts after the foundation; it has no dependency on another user story.
- **US2 (P2)**: Depends on US1 because checkout is restricted to an authenticated user and each Payment belongs to a User.
- **US3 (P3)**: Depends on US1 and US2 for the complete cross-page layout and stack acceptance run; its landing-page and styling implementation tasks can proceed in parallel once its tests are prepared.

### Within-Story Dependencies

- **US1**: T006 and T007 can run together; T008 follows the tests; T009 and T010 can run together after T008; T011 and T012 can run together after T009 and T010; T013 follows the route implementations.
- **US2**: T014 and T015 can run together; T016 follows the tests; T017 follows T016; T018 follows T017; T019 follows T018.
- **US3**: T020 and T021 can run together; T022 and T023 can run together after the tests; T024 follows the application/layout changes.

## Parallel Execution Examples

### User Story 1

```text
Run T006 and T007 in parallel: auth service unit tests and auth route contract tests.
After T008, run T009 and T010 in parallel: auth service and form validation.
After T009, run T011 and T012 in parallel: auth endpoints and protected account route.
```

### User Story 2

```text
Run T014 and T015 in parallel: payment-service tests and Stripe route/webhook contract tests.
```

### User Story 3

```text
Run T020 and T021 in parallel: shared-layout tests and Compose acceptance test.
After both tests are ready, run T022 and T023 in parallel: landing-page route and Bootstrap layout.
```

## Implementation Strategy

### MVP First

Complete Setup and Foundational tasks, then implement and validate **US1 only**. This delivers account registration, authentication, logout, and protected account access on PostgreSQL. Stop at the US1 checkpoint before starting payment work.

### Incremental Delivery

1. Setup and foundation establish the Flask/Compose base.
2. US1 delivers a tested authentication MVP.
3. US2 adds authenticated one-time Stripe card checkout and provider-confirmed status.
4. US3 completes the public page, Bootstrap consistency, deployment documentation, and Compose acceptance checks.
5. Run the entire quickstart before declaring the feature complete.

## Format Validation

- All 25 task lines use the required unchecked checkbox, sequential task ID, optional `[P]` marker, required user-story label for story tasks, and an explicit file path.
- User-story tasks are grouped by priority and include independent test criteria.
- Each constrained data-model field is cited by its canonical `Entity.field` in its model/migration implementation task.
