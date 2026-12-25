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
```
# References
