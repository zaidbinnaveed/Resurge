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

The backend job generates CycloneDX inventories with checksum-verified Syft 1.58.0. Download p08-image-inventory from the successful Actions run within 30 days. Extract under artifacts/p08 in the matching checkout and verify with `sha256sum -c artifacts/p08/checksums.txt` and `sha256sum -c artifacts/p08/inputs.txt`. The checkout SHA may be GitHub's synthetic PR merge commit. The deployment uses the PR head SHA. Check the logged Argo revision and images.txt separately. These records document build inputs and local image IDs, without implying signed release provenance.

## Operator reference

The source of truth is the [v1 OpenAPI snapshot](../../../tests/contracts/openapi.json), compared against the generated contract on every backend run. Clients send a bearer credential and X-Scope. Writes also require an operator and Idempotency-Key. Retry the same payload with its original key and handle conflicting reuse as 409. Keep compatible additions in v1. Introduce a separate version and migration plan for breaking changes. Alembic revision 004 is required for readiness. Separate migration ownership from the application role and never downgrade a retained database as a health check.

|Operation|Interface|
|---|---|
|Probe process and database separately|GET /health/live and /health/ready|
|Create, list and read incidents|POST or GET /v1/incidents and GET /v1/incidents/{uid}|
|Queue and inspect a diagnostic job|POST /v1/incidents/{uid}/diagnostic-runs and GET /v1/diagnostic-runs/{job}|
|Inspect evidence or history|GET /v1/incidents/{uid}/evidence or /audit under the same incident|
|Request cancellation|POST /v1/incidents/{uid}/cancel|

For a migrated disposable instance with PYTHONPATH=src and ephemeral runtime credentials, run `python scripts/cli_smoke.py` on a free loopback port 8000. Its two worker calls require an isolated queue. See `python -m resurge.cli --help` for individual operations. Credentials belong in the test environment, outside command arguments and repository files.

## Failure and recovery

1. On readiness loss pause ingestion and claims. Check database reachability, connection limits, grants and schema revision. Keep the incident ID and original request key. Verify readiness and read back state before retrying. Reconcile expired leases and audit history before accepting a new result.
2. Before restoration isolate writers and preserve a logical backup. Restore into a fresh database with the required roles. Check schema, grants and table contents against the source as in [the hosted drill](../../../scripts/check-p01.sh). Inspect jobs and audit sequences before switching clients. Keep the original available until verification completes.
3. On uncertain dispatch or failed verification, stop the broker, revoke temporary sync access and preserve the journal. Compare the authorized digest, revision, service UID, receipts and current Argo state. Never replay an uncertain effect. Escalate unresolved recovery. Only a separately authorized compensation may revert an effect.
4. The lab exit traps revoke access, remove the generated kind cluster and tear down the dedicated Compose project and volumes. After runner interruption verify resource ownership by the logged random project and cluster names. Never apply cleanup to an unrelated context. Retain sanitized evidence only.

The [security decision](../../adr/0002-security.md) still treats telemetry and model output as untrusted. The local credential holder, database administrator and hosted runner remain trust dependencies. Keep diagnostics away from broker authority and independent verifier credentials. The hosted checks exercise the controlled selector scenario only.
