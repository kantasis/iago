# Iago

Spec-Kit test repo

# TODO

# Installation

```bash
# install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install spec-kit
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git

# Verify
specify check

# Init the project
specify init . --integration codex --ignore-agent-tools

```

# Specify Usage:
```bash
# List integrated agents
specify integration list

# Add an agent
specify integration install cline --force

# Add an unsupported agent (generic integration)
specify integration install generic --force \
  --integration-options="--commands-dir .continue/skills --skills"

# Change the default agent:
specify integration use cline
specify integration use copilot
```
# References

## Authentication and payments application

The application requires the following environment variables. No example secret values or default credentials are committed:

- `SECRET_KEY`
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `DATABASE_URL`
- `STRIPE_SECRET_KEY`
- `STRIPE_WEBHOOK_SECRET`
- `STRIPE_PRICE_ID`

Start the stack:

```sh
docker compose up --build
```

Forward Stripe test webhooks:

```sh
stripe listen --forward-to localhost:8000/stripe/webhook
```

Run the test suite:

```sh
docker compose run --rm web pytest
```
