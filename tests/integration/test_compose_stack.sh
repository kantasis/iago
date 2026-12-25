#!/usr/bin/env sh
set -eu

docker compose up --build -d
docker compose exec -T db pg_isready
docker compose run --rm web pytest
docker compose down
