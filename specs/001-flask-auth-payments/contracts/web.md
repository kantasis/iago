# Web and Stripe Integration Contract

This application serves HTML pages and accepts Stripe webhook events. Browser routes use the session cookie; all state-changing browser forms require CSRF protection. The Stripe webhook is exempt from browser CSRF validation only because it authenticates requests using Stripe signature verification.

## Browser routes

| Method and path | Access | Contract |
|---|---|---|
| `GET /` | Public | Render the landing page using the shared template layout. |
| `GET, POST /auth/register` | Public | Render registration form; accept email and password; on success create one account and redirect to sign-in or the authenticated area. Reject malformed or duplicate registration with a safe message. |
| `GET, POST /auth/login` | Public | Render sign-in form; accept credentials; establish the authenticated session on success. Use a generic failure message for invalid credentials. |
| `POST /auth/logout` | Authenticated | End the current session and redirect to a public page. |
| `GET /account` | Authenticated | Render account identity and only that user's payments and statuses. |
| `POST /stripe/checkout` | Authenticated | Start a one-time, card-only Stripe Checkout Session for the configured offering. The client cannot choose an amount or Stripe Price ID. Redirect to Stripe-hosted Checkout on success; on configuration/provider failure, return a user-safe error. |
| `GET /stripe/return/success` | Public return URL; payment remains untrusted | Show a confirmation-in-progress or current locally recorded status. Never mark payment successful based only on the URL or query parameters. |
| `GET /stripe/return/cancel` | Public return URL; payment remains untrusted | Show that checkout was left and offer a way back. Do not change the stored payment state based only on the redirect. |

All pages extend the shared base template with the same header/navigation and footer. Browser forms use POST for state changes and include CSRF tokens.

## Stripe webhook

| Method and path | Caller | Contract |
|---|---|---|
| `POST /stripe/webhook` | Stripe | Accept the raw event body and `Stripe-Signature` header. Verify with the configured endpoint signing secret before parsing or acting on the event. |

Behavior:

- For invalid/missing signatures or malformed payloads, return a client error and make no database changes.
- For supported payment events, associate the event with the local payment using server-created provider identifiers, update state transactionally, and persist the Stripe event ID for deduplication.
- For duplicate valid events, acknowledge without applying the same transition twice.
- For unsupported valid event types, acknowledge without changing payment state.
- If persistence fails, return a retryable server error so Stripe can retry delivery.
- Never trust browser return parameters, event metadata alone, or client-supplied amounts as proof of payment.

## User-visible outcomes

- Successful payment is displayed only after authoritative Stripe confirmation is stored.
- A still-pending record is shown as awaiting confirmation, not as successful.
- Failed or canceled payments are shown as unsuccessful/canceled with a safe next step.
- A cancel return may display a cancellation message while the local record remains pending until provider state confirms expiration.
- Authentication, persistence, and provider errors do not display credentials, signing secrets, or raw provider payloads.
