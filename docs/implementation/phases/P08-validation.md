# P08 | Final engineering validation

The owner accepted [scientific closure](../../../research/p07-disposition.md) at the P07 checkpoint [59c0458](https://github.com/zaidbinnaveed/Resurge/commit/59c04585e6780050b86c0597e0bc59ae8a38cc84). Review this phase against that branch until PR 7 is accepted. Preserve research inputs and keep all optional research workloads off.

## Reproduction

Use the backend pull request workflow on a fresh hosted Ubuntu runner. It executes `bash scripts/check-p01.sh --lab` at the published head revision and `uv audit --locked`. The workflow needs Docker, a free local PostgreSQL port 55432, API port 8000 and the disposable kind cluster. Do not point it at an existing service or cluster. Keep serial execution, one API process, one worker at a time and a single lab node. No GPU, new model or external inference service is required.

The suite checks schema upgrades and reversal, API contract, ingestion, role and scope boundaries, idempotency, lease fencing, replay failures, detection, evidence and broker behavior. It compares restored table contents, checks package consistency, scans staged secrets and exercises lab observation and recovery. Keep failed trials in the accounting. The optional learning and replica switches must stay unset.

## Added checks

- Inject a connection failure into the test engine. Liveness must stay available while readiness and incident reads return a sanitized 503 with a request ID. Then close an idle PostgreSQL driver connection and require pool recovery with the same incident accessible.
- Run CLI replay with bounded subprocess waits and explicit failures even under optimized Python. Time creation through two sequential worker invocations and diagnosis, evidence and audit reads. The CLI interval includes process startup.
- Against the same real loopback server require anonymous read denial, auditor cancellation denial and 100 successful serial auditor reads of the diagnosed incident with distinct request IDs. Record client wall time (median, nearest-rank p95 and maximum), server user plus system CPU delta and maximum sampled server RSS. Reuse one connection after readiness. These are single-run diagnostics without a throughput or production SLO claim.

Record the exact CI revision, failures, measurements and remaining limits in the acceptance report. Owner review precedes P09.

## Container inventory

The hosted job scans the local runtime and database image IDs with checksum-verified Grype 0.124.0 after the lab. It fails on critical matches or scanner errors. High matches require explicit review. Counts are package matches and can repeat an advisory. The scanner does not cover the entire cluster.

The Alpine PostgreSQL 17 fixture uses a separate database-alpine volume to avoid opening an existing Debian database with a different C library and locale implementation. Use a fresh disposable project. Existing database volumes are not migrated. For retained data use a reviewed logical dump and restore into an isolated instance and validate collation-sensitive behavior before adoption.
