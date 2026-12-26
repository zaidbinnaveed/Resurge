#!/usr/bin/env bash
# Only use with an isolated disposable Compose project.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
bash scripts/verify.sh
uv sync --locked --python 3.12
uv pip check
export PYTHONPATH=src
uv run --locked ruff format --check src tests scripts migrations lab
uv run --locked ruff check src tests scripts migrations lab
uv run --locked mypy src
export COMPOSE_PROJECT_NAME="resurge-check-$(openssl rand -hex 6)"
owner=$(openssl rand -hex 24)
export RESURGE_OWNER_PASSWORD=$owner
runtime=$(openssl rand -hex 24)
export RESURGE_OPERATOR="$(openssl rand -hex 24)"
export RESURGE_AUDITOR="$(openssl rand -hex 24)"
export RESURGE_SCOPE=lab
docker compose config --quiet
trap 'docker compose down --volumes' EXIT
docker compose up -d --wait --wait-timeout 90
psql_db() {
  docker compose exec -T db psql -X -v ON_ERROR_STOP=1 -U postgres -d "$1"
}
printf "CREATE ROLE resurge_app LOGIN PASSWORD '%s';\n" "$runtime" | psql_db resurge
export RESURGE_DB="postgresql+psycopg://postgres:$RESURGE_OWNER_PASSWORD@127.0.0.1:55432/resurge"
uv run --locked alembic upgrade 001
uv run --locked alembic upgrade 002
uv run --locked alembic upgrade 003
uv run --locked alembic upgrade head
uv run --locked alembic downgrade base
uv run --locked alembic upgrade head
(
  unset RESURGE_OWNER_PASSWORD
  export RESURGE_DB="postgresql+psycopg://resurge_app:$runtime@127.0.0.1:55432/resurge"
  export COVERAGE_FILE=artifacts/.coverage
  uv run --locked pytest -W error --cov=resurge.domain --cov-branch --cov-fail-under=85 -q
  uv run --locked python scripts/cli_smoke.py
  uv run --locked python scripts/evaluate_detection.py
  if [[ ${1:-} == --lab ]]; then
    export RESURGE_SCOPE=resurge-lab
    bash scripts/lab.sh
  fi
)
docker compose exec -T db createdb -U postgres restored
docker compose exec -T db pg_dump -U postgres resurge | psql_db restored
for table in incidents requests jobs evidence audit; do
  original=$(echo "TABLE $table;" | psql_db resurge | sort | sha256sum)
  restored=$(echo "TABLE $table;" | psql_db restored | sort | sha256sum)
  [[ $original == "$restored" ]]
done
