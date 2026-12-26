FROM ghcr.io/astral-sh/uv:0.14.0 AS uv
FROM python:3.12-slim AS build
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /opt/app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --no-cache
FROM python:3.12-slim
WORKDIR /opt/app
COPY --from=build /opt/app/.venv .venv
COPY lab/app.py lab/app.py
COPY lab/probe.py lab/probe.py
USER 65532:65532
ENTRYPOINT ["/opt/app/.venv/bin/python","-IBu","lab/app.py"]
