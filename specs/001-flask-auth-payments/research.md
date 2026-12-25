# Research: Flask Authentication and Stripe Payments

## Decisions

### Flask application shape

- **Decision**: Use a Flask application factory, shared extension instances initialized by the factory, and separate `main`, `auth`, and `stripe` blueprints. Keep route handlers thin and place authentication and payment operations in service modules.
- **Rationale**: Flask's factory pattern supports isolated app configuration in tests, and blueprints are its intended unit for modular route groups. A service boundary keeps request concerns out of business workflows without introducing a second application or a generic repository layer.
- **Alternatives considered**: A single large route module would blur the requested authentication/payment boundaries; separate frontend and backend projects would add complexity without a client-side app requirement.
- **Sources**: [Flask application factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/), [Flask blueprints](https://flask.palletsprojects.com/en/stable/blueprints/).

### Language, web serving, and dependencies

- **Decision**: Target Python 3.12 and Flask 3.1. Use Flask-SQLAlchemy with SQLAlchemy 2.x, Flask-Migrate/Alembic, Flask-Login, Flask-WTF CSRF protection, psycopg 3, the Stripe Python SDK, Gunicorn, and pytest.
- **Rationale**: These libraries cover the explicit persistence, session, form-protection, migration, Stripe, production-serving, and test needs using established Flask integrations. Werkzeug password hashing is available through Flask's dependency chain; no password is stored in plaintext.
- **Alternatives considered**: Raw SQL and hand-written migrations avoid ORM dependencies but add avoidable schema and query boilerplate for this starter. Flask's development server is unsuitable as the container's production entry point.
- **Sources**: [Flask application factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/), [Flask-SQLAlchemy quick start](https://flask-sqlalchemy.palletsprojects.com/en/stable/quickstart/), [Flask-Migrate](https://flask-migrate.readthedocs.io/en/latest/), [Flask-Login](https://flask-login.readthedocs.io/en/latest/), [Flask-WTF CSRF protection](https://flask-wtf.readthedocs.io/en/1.2.x/csrf/).

### PostgreSQL persistence

- **Decision**: Use PostgreSQL as a separate Compose service, persistent named storage for local data, SQLAlchemy models, and versioned Alembic migrations. Enforce unique email, provider identifiers, foreign keys, positive payment amount, and allowed payment states in the database.
- **Rationale**: Database constraints remain effective under concurrent requests and protect invariants even if application validation is bypassed. Versioned migrations make schema setup repeatable.
- **Alternatives considered**: SQLite does not satisfy the explicit database requirement. Creating tables directly at app startup would not provide a controlled migration history.
- **Sources**: [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html).

### Compose and runtime configuration

- **Decision**: Define a Flask/Gunicorn service and a PostgreSQL service in Compose. Gate Flask startup on PostgreSQL's health check, use a persistent database volume, and keep PostgreSQL off the host-published port surface by default. Require all credentials and runtime configuration; do not provide fallback secrets or passwords.
- **Rationale**: Compose distinguishes a running container from a ready database and supports waiting on a health check. Required configuration surfaces missing setup early and honors the project rule against environment defaults. Use an untracked local environment file or equivalent operator-supplied configuration for development.
- **Alternatives considered**: Fixed sleep delays are race-prone; exposing the database port is unnecessary for normal browser acceptance; embedding credentials in the Compose file violates the configuration principle.
- **Sources**: [Compose startup order and health checks](https://docs.docker.com/compose/how-tos/startup-order/), [Docker build best practices](https://docs.docker.com/build/building/best-practices/).

### Stripe card checkout and confirmation

- **Decision**: Create a hosted Checkout Session server-side for one configured Stripe Price ID and card-only payment, using a local payment identifier as the provider idempotency key and associating it with the authenticated user. Verify webhook signatures against the original request body, process only expected payment events, and apply event deduplication and payment updates in a database transaction. The browser return page displays current recorded status and never independently marks a payment successful.
- **Rationale**: A server-selected Price ID avoids accepting client-controlled amounts. Stripe documents webhooks as necessary to reliably process payments, and event deliveries can repeat. The spec's immediate-card-only scope avoids delayed-payment UX, while a pending local state still covers the time between checkout and webhook delivery.
- **Alternatives considered**: Treating the success redirect as proof can miss payments or be forged; accepting delayed methods adds pending-state UX and later event transitions outside the approved scope; storing raw card data is unnecessary and out of scope.
- **Sources**: [Create a Checkout Session](https://docs.stripe.com/api/checkout/sessions/create), [Fulfill Checkout payments](https://docs.stripe.com/checkout/fulfillment.md?ui=full-page), [Stripe webhook security and delivery](https://docs.stripe.com/webhooks.md), [Manage webhook endpoint failures and duplicate events](https://docs.stripe.com/events/manage-webhook-endpoints).

### Bootstrap assets

- **Decision**: Use Bootstrap 5.3.9 CSS from its documented CDN in the shared base template, pinned to the exact version and protected with Subresource Integrity. Add only a small application stylesheet for project-specific details.
- **Rationale**: This satisfies the requested Bootstrap styling without introducing a JavaScript package manager or asset build pipeline. A shared base template keeps the header, navigation, footer, and responsive layout consistent.
- **Alternatives considered**: Vendoring Bootstrap avoids a browser-time CDN dependency but adds asset update and packaging work; custom CSS alone does not meet the explicit Bootstrap request.
- **Sources**: [Bootstrap 5.3 introduction and CDN integrity guidance](https://getbootstrap.com/docs/5.3/getting-started/introduction/).

## Operational Assumptions

- The initial deployment is a single web service instance with one configured offering and no formal performance, availability, or concurrent-user objective.
- Operators provide the Stripe Price ID, Stripe secret key, webhook signing secret, Flask session secret, and PostgreSQL credentials at runtime. No example secret values or default credentials are committed.
- Session cookies use `HttpOnly` and `SameSite` protections; the `Secure` flag is enabled for HTTPS deployments.
- Stripe test mode and Stripe CLI forwarding are used for local end-to-end tests; production webhook setup requires an externally reachable HTTPS endpoint.
- Bootstrap's CDN is available to the user's browser. If offline operation or avoiding a third-party asset request becomes a requirement, Bootstrap should instead be bundled locally.
