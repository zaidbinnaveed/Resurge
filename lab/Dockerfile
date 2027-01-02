FROM ghcr.io/astral-sh/uv:0.14.0 AS uv
FROM python:3.12-alpine@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc AS build
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /opt/app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --no-cache
FROM python:3.12-alpine@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc
WORKDIR /opt/app
COPY --from=build /opt/app/.venv .venv
COPY lab/app.py lab/app.py
COPY lab/probe.py lab/probe.py
USER 65532:65532
ENTRYPOINT ["/opt/app/.venv/bin/python","-IBu","lab/app.py"]
