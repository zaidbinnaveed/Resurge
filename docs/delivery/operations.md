# Installation and operations · v0.1.0

## Choose a mode

|Mode|Required environment|Effect|
|---|---|---|
|Transcript|Python 3.12 standard library, any supported host|Displays the archived lab output. No network or credentials.|
|Local regression|Git, Python 3.12, uv 0.14.0, locked development dependencies|Runs tests that need no database or cluster.|
|Backend drill|Disposable Linux x86-64, Bash 5, Git, Docker Engine and Compose v2 with build support, uv, Python 3.12, OpenSSL, GNU utilities, grep, sed, awk and standard shell tools|Creates a new loopback database, exercises the API, tests migrations and removes that project.|
|Hosted lab|Backend tools plus kubectl, curl, tar, jq, GNU sha256sum, network access to GitHub, package and image registries, Alpine repositories and scanner feeds|Builds a one-node cluster, injects the approved synthetic selector fault and verifies recovery.|
|Optional CPU replay|Isolated Windows x64, verified private development assets, compatible Visual C++ runtime, local PostgreSQL and locked environment|Runs the historical read-only model integration on exposed cases only.|

Use the [LOW_MEMORY profile](../../configs/LOW_MEMORY.env) as a planning record. One worker, CPU only, one model invocation at a time, 2,048-token integrated context. The file does not configure the OS or limit processes automatically. Keep the Kubernetes and container scans on hosted runners on constrained hardware. Do not run unrelated jobs beside the CPU smoke.

## Fresh checkout

Use the canonical HTTPS remote. The hygiene check expects that URL and a clean Git index. An extracted source archive is sufficient for reading and offline playback but lacks the Git history required by validation.

```sh
git clone https://github.com/zaidbinnaveed/Resurge.git
cd Resurge
git switch --detach v0.1.0
git rev-parse HEAD
python -I scripts/demo.py
```

Use the Python 3.12 executable available on your platform, for example python3.12 or py -3.12. The [48-second terminal recording](demo.cast) uses asciicast v2. It contains actual CLI output paced for reading. The timestamps control playback and do not measure recovery. The [original text](../implementation/diagnostics/P09-demo.txt) requires no player.

## Locked environment and regression

From the repository root, use uv 0.14.0 with a Python 3.12 interpreter. A first sync needs package registry access or a complete local cache. No global pip install is required.

```sh
uv sync --locked --python 3.12
uv pip check
uv run --locked python -m pytest -W error -q tests/test_domain.py tests/test_broker.py tests/test_bedi.py tests/test_detection.py tests/test_denial.py tests/test_lab_contracts.py tests/test_replay.py tests/test_demo.py
```

These tests use temporary directories and synthetic fixtures. The full suite additionally requires a migrated disposable database, owner-created role, isolated queue and generated credentials. Use the drill below. Do not aim a full test run at a persistent instance.

## Disposable Linux integration

Reserve TCP 55432 for PostgreSQL, 8000 for the API and 19090 for the Prometheus forward. Use a fresh Linux runner and its own Docker daemon. The bundled database image uses a separate Alpine volume. A previous Debian data directory cannot be attached as a migration shortcut. Use logical export and restore into a separate instance if necessary.

```bash
bash scripts/check-p01.sh
```

The hosted workflow instead runs the cumulative variant from a clean, published commit. Run it only on an authorized disposable lab with no production credentials or local clusters in scope.

```bash
bash scripts/check-p01.sh --lab
uv audit --locked
bash scripts/scan-images.sh
```

The first command includes the backend drill. It fetches checksum-verified kind, Calico and Argo CD assets. Argo CD needs the exact commit on the canonical remote. Keep optional RUN_LEARN and RUN_REP switches unset. The job uses a randomly named Compose project, restricted runtime login, fresh lab kubeconfig and temporary observer identity. It exercises the CLI, a synthetic detection regression, actual lab requests, negative controls, restore comparison and teardown. It intentionally downgrades and reapplies the schema on its own fresh database. The scanner expects the two built Docker images to remain on the runner.

The [workflow](../../.github/workflows/backend.yml) also converts raw stdout into a bounded demonstration summary. The [P08 runbook](../implementation/phases/P08-validation.md) explains inventory verification and restore checks. Automated cleanup owns only the generated project and cluster. After interruption inspect their identities before removal. Preserve redacted failure records and never retry an uncertain mutation automatically.

## Interactive API in a separate test instance

For a longer interactive session, use a separate empty PostgreSQL 17 database. Provide a migration owner and an independently generated restricted LOGIN named resurge_app before migration. Do not grant that role database ownership. Provision environment values through a secure process environment. Never put literal credentials in a file under version control, a URL in a shell command, an issue or a screenshot.

|Variable|Setting|
|---|---|
|PYTHONPATH|src relative to the repository root|
|RESURGE_DB|SQLAlchemy postgresql+psycopg connection URL with the current role, loopback host and dedicated database|
|RESURGE_SCOPE|One nonempty lab identifier at most 64 characters, identical across the API and client|
|RESURGE_OPERATOR and RESURGE_AUDITOR|Distinct randomly generated 32-byte hex values. Never send tokens on a public connection.|
|RESURGE_OWNER_PASSWORD|Disposable Compose initialization only. Never pass this value to the API or worker.|

With PYTHONPATH set, run `uv run --locked alembic upgrade head` as the migration owner. Switch RESURGE_DB to resurge_app and remove owner credentials before starting any application process. Use the same runtime environment in both terminals.

```bash
uv run --locked uvicorn resurge.api:create_app --factory --host 127.0.0.1 --no-access-log
```

In the client terminal check both health routes, then use the returned incident ID for the remaining commands. Use fresh keys for a new logical request. These commands demonstrate the synthetic CLI path and cannot dispatch a repair.

```bash
curl -fsS http://127.0.0.1:8000/health/live
curl -fsS http://127.0.0.1:8000/health/ready
uv run --locked python -m resurge.cli create checkout-1 --key ingest-1
read -r -p "Incident UUID from create: " incident
uv run --locked python -m resurge.cli run "$incident" --key run-1
uv run --locked python -m resurge.worker
uv run --locked python -m resurge.cli show "$incident"
uv run --locked python -m resurge.cli evidence "$incident"
uv run --locked python -m resurge.cli audit "$incident"
```

Stop the API with Ctrl+C and close the test environment. For an automated equivalent use the [CLI smoke](../../scripts/cli_smoke.py). The [OpenAPI snapshot](../../tests/contracts/openapi.json) is authoritative. The running application intentionally disables interactive documentation.

## Development reproduction boundary

No model or dataset is distributed. The public release works without either. On the original Windows setup, the integrated smoke uses the [asset manifest](../../research/manifests/low-memory.json), llama-completion.exe, its matching DLLs and Qwen3-0.6B Q8_0. Use verified local files under artifacts/llama and artifacts/qwen.gguf, or identical RESURGE_BINARY and RESURGE_MODEL overrides. Keep the [pinned scorer sources](../../research/manifests/development.json) under artifacts/cloud/scorer, d14 and d22 tool_cache.json under artifacts/cloud/observations per ID, and the matching milestone.json under artifacts/cloud/labels per ID. Keep scorer inputs out of inference. With the disposable database at migration 004, the restricted environment and PYTHONPATH=src, run `uv run --locked python scripts/verify_replay.py`. Eight scorer controls precede two sequential smoke passes. Preserve failures. The [development verifier](../../research/p07_verify.py) additionally needs the original Git objects, all 24 already-exposed assets and pinned harness. Neither workflow authorizes new acquisition or independent evaluation.

## Troubleshooting

|Symptom|Check and action|
|---|---|
|Git hygiene fails|Check the HTTPS origin, staged files, untracked paths and LF normalization. Do not disable secret checks.|
|No compatible interpreter or package|Confirm the Python 3.12 executable and lockfile. Retry with the correct registry or verified cache. Avoid upgrading the lock to work around a download issue.|
|Port occupied or Docker unavailable|Use a clean disposable runner. Do not stop unknown workloads.|
|Live returns 200 but ready returns 503|Check connectivity, grants and Alembic 004. Pause claims while storage is unavailable.|
|401, 403 or 409|Check the credential, permission and scope, then the request key and original payload. Never elevate the observer to bypass a denial.|
|Argo fails to converge|Confirm the published SHA, image availability, service selector and isolated context. Stop if revision or UID differs.|
|Verifier rejects restored service|Keep escalation, compare fresh receipts and policy, and reconcile the journal. The fourth trial intentionally rejects closure.|
|Nonzero audit or scanner result|Distinguish scanner failure from package matches. Record the finding and re-evaluate exposure before release. Existing acceptance does not cover new risks.|
|CPU replay cannot start|Verify digests, DLLs, free memory, scoped role and data access. Missing private assets do not justify downloading reserved cases.|

## Report authoring

The supplied [PDF](Resurge.pdf) has no runtime dependency. For maintainers only, run [build_report.py](build_report.py) from the repository root in a separate Python 3.12 environment with ReportLab 5.2.0, Pillow 13.1.0 and charset-normalizer 3.5.3. The source is [report.md](report.md). The publisher typesets this document's specific headings, tables and two diagrams. The release check used pypdf 7.4.2 for independent extraction. These tools are outside the runtime lock.
