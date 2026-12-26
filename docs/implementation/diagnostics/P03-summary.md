# P03 diagnostics | 2026-12-26

Windows 10 Pro, LOW_MEMORY CPU profile, 2609652 KiB free at preflight. Local PostgreSQL 16.2, Python 3.12.16, uv 0.14.0. No usable local Docker engine. Hosted Linux is the designated Compose and kind environment.

Resolved OpenTelemetry SDK 1.46.2 and prometheus-client 0.27.0 through the lock. Local uv audit --locked reported no known findings in 45 packages. Applied migration 004 to the prior DB. Eleven local HTTP and signal tests passed. A separate pytest invocation initially failed collection because the executable did not put the project root on the import path. Added the root to pytest configuration. The DB-backed observation test then passed. Three manifest tests passed and Bash syntax checks passed.

Raw local diagnostics stay under artifacts. The hosted workflow runs bash scripts/check-p01.sh --lab. Verify target revision, resource usage, real RBAC and packet denials, Prometheus exemplars, outage escalation, restored transaction and cleanup from job logs. No live cluster ran on this laptop.

Final Windows regression exited 0. Ruff checked 30 files and mypy checked nine source modules. pytest -W error passed 40 tests in 12.56 s with zero skipped or failed and full domain branch coverage. CLI replay succeeded. Eight isolated scorer controls passed. Two repeated real CPU replays produced equal traces, metrics and token counts. See artifacts/p03.xml and artifacts/verify-aab6f60c68804a8fbe8fad3ba6d3b1cb.json. These remain development runs.
