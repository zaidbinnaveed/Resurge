# RESURGE

Run **`python -I scripts/demo.py`** for the offline [P09 walkthrough](docs/implementation/phases/P09-demonstration.md). Follow a payment outage from the first alert to a verified recovery and a deliberate refusal to close. The [acceptance report](docs/implementation/diagnostics/P09-acceptance.md) links the recorded evidence. Each successful backend run publishes its own measurements in the Actions summary.

[P08 validation and recovery runbook](docs/implementation/phases/P08-validation.md) · [Engineering evidence](docs/implementation/diagnostics/P08-acceptance.md) · [API v1 contract](tests/contracts/openapi.json)

Use a fresh disposable Compose project for the pinned PostgreSQL 17 Alpine fixture. It uses a separate volume. Existing Debian volumes are not migrated automatically.

A research project on evidence-driven Kubernetes diagnosis and independently verified recovery in a disposable lab. P00 through P06 are accepted engineering milestones. [P07-A consolidation](research/consolidation.md) records the research findings and limitations. The selected Cloud-OpsBench candidate achieved 22/24 on exposed development cases. [P07 closed as ineligible](research/p07-disposition.md) because the independent group ceiling fails the power requirement. Generalization remains unverified. See the [owner-approved release scope](docs/adr/0008-release-scope.md).

Read the [blueprint](RESURGE_Master_Engineering_Blueprint_2026-2027.md), [ledger](docs/implementation/PHASE_STATUS.md), [decisions](docs/adr/0001-foundation.md) and [evaluation draft](docs/benchmark-protocol.md).

From the repository root in Git Bash or Linux Bash 5 with Git and GNU core utilities, run the following after reviewing and staging intended changes.

```bash
git status --short --branch
bash scripts/verify.sh
```

The check compares the working tree to the index, validates repository hygiene and writes local evidence under artifacts/. Failure returns nonzero. Inspect the named check, fix the cause, stage reviewed files and rerun. No services start or require cleanup. Keep raw reports private.

## P03 disposable lab

Use a clean published commit on an isolated Linux x86-64 runner with Docker Compose, kubectl, Git, curl, OpenSSL, uv 0.14.0 and free loopback ports 55432, 8000 and 19090. Run `bash scripts/check-p01.sh --lab` at the root. It executes the cumulative tests, then creates a single-node kind cluster with its own context and pulls the same revision through Argo CD. Internet access is required for public images, upstream manifests and Git. Expect a synthetic success, a rejected direct payment path, an unavailable service with escalation and a successful transaction after sync. Failed checks return nonzero. The exit handler deletes the named disposable cluster and Compose volumes. Inspect failed cleanup on isolated runners before reuse.

See [lab design and permissions](docs/adr/0005-lab.md). On LOW_MEMORY Windows use the locked environment and disposable PostgreSQL to run `python -m pytest -W error` with the P01 runtime environment. Reserve the full cluster test for GitHub Actions when Docker or memory is insufficient.

## CI policy

Require bootstrap on each pull request and main push. Review workflow changes independently. Hosted checks use a read-only token without persistent credentials or deployment access. Retain this suite as new suites arrive. Verify exact main SHA and green checks before advancement. Branch rule configuration remains unverified.

## P01 development replay

Use Linux Bash, Git, uv 0.14.0, Python 3.12, OpenSSL, GNU utilities and Docker with Compose. Reserve loopback ports 55432 and 8000. In a clean checkout run `bash scripts/check-p01.sh`. This tests the locked environment and starts a disposable PostgreSQL 17 project with generated credentials. It migrates, tests, runs a real CLI smoke, checks a restore and removes its own Compose volumes on exit. A nonzero result blocks acceptance. Inspect the failed step before rerunning. Never point the destructive migration drill at a shared database.

The P01 API continues to enqueue a deterministic fixture. For the separate P02 development runner see [the offline replay procedure](docs/adr/0004-local-replay.md). Run `python scripts/verify_replay.py` in the activated locked environment after artifact preparation and database setup for eight isolated scorer controls and two independent real replay passes. This requires the verified Windows CPU artifacts. The full upstream harness smoke is a separate command. See [phase status](docs/implementation/PHASE_STATUS.md) before interpreting results.

For an existing isolated development database provision a restricted login named resurge_app. Set RESURGE_DB to a postgresql+psycopg URL for the migration owner, run `uv run --locked alembic upgrade head`, then switch RESURGE_DB to the application login. Use separate random 32-byte hex credentials for RESURGE_OPERATOR and RESURGE_AUDITOR and a single lab name for RESURGE_SCOPE. Keep values out of Git and command history.

With PYTHONPATH=src and the runtime environment exported, start `uv run --locked uvicorn resurge.api:create_app --factory --host 127.0.0.1 --no-access-log`. In another configured shell run `uv run --locked python -m resurge.cli create checkout-1 --key ingest-1`, then `uv run --locked python -m resurge.cli run UUID --key run-1` using the returned incident UUID. Run `uv run --locked python -m resurge.worker` once and inspect the same UUID with the CLI show, audit and evidence commands. Stop the API with Ctrl+C. All diagnosis evidence is synthetic.
