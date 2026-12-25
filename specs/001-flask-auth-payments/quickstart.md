# Quickstart: Flask Authentication and Stripe Payments

This guide describes the acceptance path for the planned application. It does not include credentials; operators must supply real local/test values.

## Prerequisites

- Docker Engine with Docker Compose v2.
- A Stripe test-mode account and one configured one-time Price that accepts cards.
- Stripe CLI for forwarding test webhook events to a local Compose service.
- Required runtime configuration supplied by the operator:
  - `SECRET_KEY`.
  - `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`.
  - `DATABASE_URL`.
  - `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, and `STRIPE_PRICE_ID`.

No values for these secrets or credentials are provided as defaults in the project. Keep local secret configuration out of version control.

## Start the application

1. Start Stripe CLI webhook forwarding to the configured local `/stripe/webhook` address and capture its signing secret.
2. Supply all required runtime configuration, including that webhook secret, to Compose using the local development method documented by the implementation.
3. Start the Flask and PostgreSQL services:

   ```sh
   docker compose up --build
   ```

4. Confirm that PostgreSQL reports healthy, the Flask service starts only after database readiness, and the web page is reachable at the configured application address.
5. Open the landing page and verify the shared Bootstrap header, navigation, and footer render.

The application startup path applies versioned database migrations before serving requests. A missing required setting or an unavailable database must fail visibly rather than start with a fallback secret or an empty success state.

## Validate account flows

1. Register an account using a valid email address and password.
2. Confirm a duplicate email is rejected without creating a second account.
3. Sign in, open the account page, and confirm the account is authenticated.
4. Sign out and confirm a protected account page is no longer available.
5. Submit invalid credentials and confirm a generic, non-sensitive failure message.

## Validate Stripe test checkout

1. Confirm Stripe CLI is forwarding events and the application has the CLI's signing secret configured.
2. Sign in and begin checkout. Confirm that the browser is redirected to Stripe-hosted checkout and that the configured offering is the only amount being charged.
3. Complete a successful test card payment. Confirm the application records and displays success only after the signed webhook is processed.
4. Repeat with a declined card and with the cancel link. Confirm neither case is displayed as successful.
5. Deliver the same test event again and confirm that it does not duplicate or regress the payment record.
6. Return to the success page before webhook delivery and confirm that the page shows a pending/confirmation state rather than success.

## Automated validation

Run the test suite inside the application environment:

```sh
docker compose run --rm web pytest
```

The automated checks should include:

- Unit tests for email normalization, authentication service behavior, and payment state transitions.
- Route tests for registration, sign-in/out, authorization, and shared templates.
- PostgreSQL-backed tests for uniqueness, foreign keys, and payment persistence.
- Webhook tests for valid signatures, invalid signatures, duplicate event IDs, unsupported event types, and transaction rollback.
- Compose acceptance checks for database health ordering, migrations, and the server-rendered account/payment paths.
