FROM ghcr.io/astral-sh/uv:0.14.0@sha256:63f073253f2826c7776cfd6072c08003422c4ada0ed87c7edc734ad2358f2c7f AS uv
FROM python:3.12-alpine@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc AS build
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /opt/app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --no-cache
FROM python:3.12-alpine@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc
RUN apk upgrade --no-cache && python -m pip uninstall -y pip
WORKDIR /opt/app
COPY --from=build /opt/app/.venv .venv
COPY lab/app.py lab/app.py
COPY lab/probe.py lab/probe.py
USER 65532:65532
ENTRYPOINT ["/opt/app/.venv/bin/python","-IBu","lab/app.py"]
