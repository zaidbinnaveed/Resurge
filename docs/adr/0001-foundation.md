# ADR 1 | Architecture and local compute

Selected for provisional scope v1. Use a modular monolith with isolated worker identities. The coordinator alone advances incidents. Commit transitions, leased jobs and append-only audit events together in PostgreSQL 17. Fence stale attempts by generation and enforce idempotency by key and content. This avoids a second queue while retaining a database availability dependency. Exercise restore and crash recovery in P01.

Target Python 3.12, uv, FastAPI, Pydantic 2, SQLAlchemy 2 and Alembic with Ruff, mypy and pytest. Verify compatibility and lock before use. Start with loopback CLI and API. Keep replay offline. Use Compose for dependencies, kind with Calico, Kustomize and Argo CD for the lab. Correlate structured logs, traces and Prometheus windows via OpenTelemetry.

Use Git Bash for bootstrap because the host lacks Python. For subsequent phases seek approval for a supported Linux environment, official uv distribution and Docker Engine with Compose, then verify upstream checksums and lock versions. No subscription or hardware purchase assumed.

Profile one CPU llama.cpp worker with a compact 0.6–2B quantized GGUF candidate before sizing the study. Run replay separately from the three-service seeded gateway, checkout and mock payment lab. Measure peak memory and startup under load before committing to capacity. Require additional resources if simultaneous live verification cannot fit safely.
