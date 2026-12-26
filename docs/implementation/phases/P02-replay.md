# P02 development replay | 2026-12-26

Codex on Windows LOW_MEMORY. Started from verified main ledger d12cdf25497e0c9b453383fed9dd297b7af144bf after P01 merge a8ae837db5d11e5ee3ab899e8a8ea8e86d4daa5c. [Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51935630406) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51935630299) passed on the ledger. Pre-change local regression passed 37 bootstrap checks and 13 tests.

## Contracts and controls

[ADR 4](../../adr/0004-local-replay.md) documents preparation, licenses, limitations and CPU replay. Use the checked-in development and ReAct manifests for source integrity. Preserve the v1 HTTP contract, maintain distinct development snapshot jobs and never let the original worker silently claim real-model work. Use the authenticated operator interface to create incidents. The trusted runner enqueues selected snapshots in the dedicated test database. Only fixed cache reads and an offline inference process are in scope. The scorer executes separately with label access. Replay has no cluster integrations.

Test malformed and oversized output, absent or changed artifacts, unknown tools and cases, exhausted budgets, permission boundaries, prompt filtering and timeout. Exercise API to PostgreSQL to worker to evidence and audit. Test expired ownership, restart, escalation and repeated score equality. Preserve all previous checks. A missing diagnosis receives no joint credit. No metric threshold defines engineering success at this stage.

## Handoff

Review [diagnostics](../diagnostics/P02-summary.md) and the PR for actual results. Require authorized integration, matching remote main and green bootstrap and backend runs. Do not start P03 until accepted. No frontend work.
