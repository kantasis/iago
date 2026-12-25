# Data Model: Flask Authentication and Stripe Payments

## User

Represents one registered person.

| Field | Type / constraint | Purpose |
|---|---|---|
| `id` | Primary key | Internal account identifier |
| `email` | Required, normalized, unique | Sign-in identity |
| `password_hash` | Required | Verifies passwords without storing plaintext |
| `created_at` | Required timestamp | Account creation time |
| `updated_at` | Required timestamp | Last account update time |

Validation:

- Trim surrounding whitespace and normalize email consistently before lookup or persistence.
- Enforce uniqueness in PostgreSQL as well as in request validation.
- Hash passwords with Werkzeug's password-hashing helpers; never persist or log submitted passwords.
- Do not expose password hashes in templates or API responses.

## Payment

Represents one user's attempt to pay for the configured one-time offering.

| Field | Type / constraint | Purpose |
|---|---|---|
| `id` | Primary key | Local payment identifier |
| `user_id` | Required foreign key to `User.id` | Account that owns the payment |
| `stripe_checkout_session_id` | Nullable until Checkout Session creation; unique when present | Associates the local record with hosted Checkout |
| `stripe_payment_intent_id` | Optional, unique when present | Associates the confirmed charge attempt |
| `amount_minor` | Required positive integer | Amount in the smallest currency unit |
| `currency` | Required three-letter currency code | Currency used for the configured Stripe Price |
| `status` | Required constrained value | Local payment lifecycle state |
| `created_at` | Required timestamp | Payment initiation time |
| `updated_at` | Required timestamp | Last authoritative status update |

Relationships and validation:

- A user has zero or more payments; each payment belongs to exactly one user.
- Amount and currency come from the server-configured Stripe Price or verified Stripe state, never from a browser-submitted price.
- Database constraints enforce the user relationship, unique Stripe identifiers, positive amount, and valid status values.
- Payment records contain provider identifiers and payment summary only; no card number, CVC, or other raw card data is stored.
- Account pages query payments by the authenticated user's identifier.

### Payment state transitions

```text
pending -> succeeded
pending -> failed
pending -> canceled
failed -> succeeded
failed -> canceled
```

- A payment begins as `pending` when checkout is initiated.
- The Checkout Session identifier is attached after Stripe creates the session; a stable local payment identifier is used as the provider idempotency key.
- A valid Stripe event or an authoritative server-side retrieval may transition it to a terminal state.
- A browser redirect may show a return message but cannot independently set `succeeded`.
- A failed card attempt may later succeed if the customer retries within Checkout. A succeeded or canceled payment cannot be moved back to an earlier state by a duplicate or stale event.
- A cancel redirect alone does not set `canceled`; the provider must confirm expiration or an authoritative retrieval must confirm a canceled/expired session.
- The exact mapping of Stripe event types to local states is implemented and tested in the payment service.

## StripeEvent

Stores the minimum information required to make webhook processing idempotent.

| Field | Type / constraint | Purpose |
|---|---|---|
| `id` | Primary key | Internal record identifier |
| `stripe_event_id` | Required, unique | Prevents applying the same provider event more than once |
| `event_type` | Required | Records which supported event was processed |
| `processed_at` | Required timestamp | Supports audit and operational diagnosis |

Validation and processing:

- Verify the Stripe signature using the exact raw request body before trusting any event fields.
- Persist the unique event identifier and any payment transition in the same transaction.
- On a duplicate event identifier, make no state change and return a successful acknowledgement after recognizing the duplicate.
- Do not persist the complete event payload unless a later operational requirement justifies retaining it.
