# Resurge v0.1.0 | Release record

**Audience** — engineers and university evaluators using a disposable educational lab. This is the first versioned checkpoint. The tag follows the package version in [pyproject.toml](../../pyproject.toml). The API contract remains v1. Production deployment is outside scope.

## Delivery index

- [Technical report](Resurge.pdf) and [Markdown source](report.md)
- [Installation, configuration and troubleshooting](operations.md)
- [Presentation outline and viva](defense.md), [terminal recording](demo.cast) and [walkthrough](../implementation/phases/P09-demonstration.md)
- [Security policy](../../SECURITY.md), [residual risk review](../implementation/diagnostics/P08-acceptance.md) and [research register](../../research/README.md)
- [Provisional course mapping](../implementation/COURSE_REQUIREMENTS.md). University-specific compliance is unverified.

## Phase completion ledger

|Phase|Delivered outcome|Record|
|---|---|---|
|P00|Repository governance, bootstrap checks and LOW_MEMORY constraints|[Foundation](../adr/0001-foundation.md)|
|P01|FastAPI, PostgreSQL, idempotent ingestion, worker and audit|[PR 1](https://github.com/zaidbinnaveed/Resurge/pull/1)|
|P02|Offline CPU model replay and isolated scoring|[PR 2](https://github.com/zaidbinnaveed/Resurge/pull/2)|
|P03|Disposable kind deployment, telemetry and access controls|[PR 3](https://github.com/zaidbinnaveed/Resurge/pull/3)|
|P04|Persistent detector and seeded baseline evaluation|[PR 4](https://github.com/zaidbinnaveed/Resurge/pull/4)|
|P05|Budgeted evidence collection and abstention|[PR 5](https://github.com/zaidbinnaveed/Resurge/pull/5)|
|P06|Bounded broker, GitOps sync and separate verifier|[PR 6](https://github.com/zaidbinnaveed/Resurge/pull/6)|
|P07-A / P07|Research consolidation and owner-accepted INELIGIBLE confirmation closure|[PR 7](https://github.com/zaidbinnaveed/Resurge/pull/7)|
|P08|Engineering validation, image fixes and scoped residual risk acceptance|[PR 8](https://github.com/zaidbinnaveed/Resurge/pull/8)|
|P09|Owner-accepted CLI/API demonstration and negative control|[PR 9](https://github.com/zaidbinnaveed/Resurge/pull/9)|
|P10|Release package, recorded walkthrough, academic report and reproducibility checks|[Release checks](../../.github/workflows/backend.yml)|

## What to verify

The release identity is the annotated tag v0.1.0 on the validated main commit. Resolve it with `git rev-parse 'v0.1.0^{commit}'` and compare with the commit shown by the successful main workflows. The tag identifies the source tree. GitHub archive compression and the live Alpine repositories can change independently of that tree. Use the built image IDs and CycloneDX inventories from the corresponding job for an exact build comparison.

1. Run `python -I scripts/check_delivery.py` from the repository root. On a clean LF checkout also run `sha256sum -c docs/delivery/SHA256SUMS`. The manifest covers the named delivery files, representative evidence, configuration and lock. The Git tree covers the manifest itself. The [initial bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/53343775763) caught a Windows CRLF digest for the historical development CSV. The corrected manifest uses Git's LF text bytes. The Python check normalizes CRLF for text only. PDF bytes are checked exactly. Historical results were unchanged.
2. Use the [operator guide](operations.md) to run the transcript and locked regression subset. The hosted checks use a fresh checkout, disposable database, verified lab revision, security scans and a generated summary. The summary must show three normal recoveries and one forced escalation. Timings may vary.
3. Inspect both [bootstrap](../../.github/workflows/bootstrap.yml) and [backend](../../.github/workflows/backend.yml) on the release commit. Download p08-image-inventory from the run while retained. Authentication may be required. The artifact is retained for 30 days. The report and transcript remain in Git. No signed supply-chain attestation is claimed.
4. The [P09 record](../implementation/diagnostics/P09-acceptance.md) is the fixed source for academic demonstration numbers. Fresh CI timings belong to their own job. The private Windows replay requires previously verified assets and credentials for a disposable database. Those files are not distributed.

## Acceptance boundaries

The detector missed five pressure episodes. Hybrid BEDI correctly identified both fields in 22/24 exposed development snapshots. Independent diagnostic superiority remains unestablished and autonomous root cause identification remains unverified. The [confirmation decision](../../research/p07-disposition.md) records the statistical and access constraints. Controlled recovery validates only the separately authorized workflow. Production readiness has not been established.

The eleven high package matches are accepted only for the isolated educational setup under the documented restrictions. Stop and reassess changed matches or exposure. Neither the two-image inventory nor the index secret-pattern check is exhaustive. No real data, model weights or credentials belong in the public release.

## Maintenance notes for 2027

Refresh expiring inventories before any new demonstration, monitor the three retained advisories, rebuild and rerun the same gates after reviewed dependency changes, and repeat the logical restore check after a database change. If an official rubric arrives, reconcile it with the evidence index. These maintenance notes authorize no new experiments or deployment.

## CV entry

Built Resurge, a Python and PostgreSQL incident investigation system for a disposable Kubernetes lab. Implemented scoped GitOps recovery with Argo CD, transaction-based verification and CI security checks. Demonstrated three verified recoveries and one deliberately escalated control in four payment-service disruption trials.
