# P08 | Engineering acceptance evidence

**Ready for owner review of the bounded CLI/API demonstration. Hold P09 until residual risk and scope are accepted.** No production or release approval is implied.

## Patched checkpoint

At [2220fd8](https://github.com/zaidbinnaveed/Resurge/commit/2220fd8f9e112bd279bf5e5b9e1b8b58559eb4c3), [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/53313414411) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/53313414383/job/165105480324) passed on fresh hosted infrastructure. The [CycloneDX bundle](https://github.com/zaidbinnaveed/Resurge/actions/runs/53313414383) (artifact 18472290640, subject to sign-in and retention) has archive SHA-256 2130de826e3b252a4b349842c3bbff2edd3a5475779e6aec3adce4c19f689ab1 and 30-day retention.

- All 114 tests passed in 12.70 seconds. Domain branch-inclusive coverage was 100%. No known vulnerabilities were reported for 45 locked Python packages.
- CLI elapsed time was 1,292.3 ms. For 100 serial reads, median was 1.708 ms, p95 was 1.794 ms and maximum was 1.943 ms. Server CPU delta was 0.110 seconds and maximum sampled RSS was 84,762,624 bytes. The node snapshot was 9.78% CPU and 1.58 GiB.
- Four observation intervals ranged from 7.790 to 7.917 seconds. End-to-end adjudication took 17.146 to 17.216 seconds. All four diagnostic paths abstained. Three independent receipt checks accepted recovery and one rejection control escalated. No unauthorized effect was observed in these trials.

|Image|Critical|High|Medium|Low|Negligible|
|---|---:|---:|---:|---:|---:|
|Lab|0|6|44|2|2|
|PostgreSQL|0|5|3|0|0|

Grype listed no fixed version for any high match. Eleven matches correspond to three advisories. This assessment applies only to these disposable workloads.

- [BusyBox advisory](https://nvd.nist.gov/vuln/detail/cve-2026-157324) concerns httpd CGI handling. Neither fixture starts BusyBox httpd or CGI.
- [OpenSSL advisory](https://www.cve.org/CVERecord?id=CVE-2026-120664) concerns certificate validation with permissive error handling. Neither fixture configures a permissive verification callback. Keep the database on loopback and synthetic services inside the lab. Reassess before exposing TLS endpoints.
- [SQLite advisory](https://nvd.nist.gov/vuln/detail/cve-2026-159452) concerns FTS5 processing. The synthetic service and probe do not consume SQLite files. The host broker journal is outside these image scans.

No affected execution or authorization path was identified in this scope. The libraries remain flagged. Request explicit owner acceptance, rebuild when fixes arrive and review lower-severity matches before release. The scan excludes infrastructure images and host packages. Package updates, scanner feeds and runner versions can change between runs.

## Section 15 review

The [operator runbook](../phases/P08-validation.md) covers API contracts, migrations, backup, cleanup and build provenance. The domain test enumerates allowed and denied pairs. The remaining sections record auth, network, broker and verification checks. CPU replay and lab telemetry are separate demonstrations. ADR 0008 and the accepted P07 closure document why there is no independent benchmark result. No algorithm, prompt or scorer changed. The [course mapping](../COURSE_REQUIREMENTS.md) remains provisional pending the official rubric. Final release pinning, clean release-candidate reproduction and owner approval remain outstanding.

## Scope and provenance

The [P07 closure](../../../research/p07-disposition.md) on [draft PR 7](https://github.com/zaidbinnaveed/Resurge/pull/7) passed [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/53307401875) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/53307401869) at 59c0458. Its 113 tests passed in 11.19 seconds. Independent generalization remains unknown.

[Draft PR 8](https://github.com/zaidbinnaveed/Resurge/pull/8) is stacked on PR 7. The measurements below come from [8e57da8](https://github.com/zaidbinnaveed/Resurge/commit/8e57da8afe9790dcf260104c4c77d78c80dde582), [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/53307718787) and the [hosted backend job](https://github.com/zaidbinnaveed/Resurge/actions/runs/53307718816/job/165087643722). See [reproduction and measurement definitions](../phases/P08-validation.md). Later runs are separate observations. Never pool runs as independent evidence.

## Regression and resilience

- The serial Windows subset passed 52 tests in 6.12 seconds with warnings treated as errors. Run the virtual environment's Python with `-m pytest -W error -q tests/test_broker.py tests/test_domain.py tests/test_replay.py tests/test_bedi.py tests/test_lab_contracts.py tests/test_denial.py tests/test_detection.py`.
- Hosted Ubuntu passed 114 tests in 11.38 seconds with 100% branch-inclusive coverage for resurge.domain only. Locked synchronization, dependency consistency, formatting, lint, strict type checks, schema upgrade, downgrade and re-upgrade all passed.
- The integration fixture exercised idempotent ingestion, conflicting keys, scope and role enforcement, cancellation, restart, expired leases, replay fencing and rollback. Closing an idle driver connection tested real PostgreSQL pool recovery. A separate injected connection exception produced sanitized 503 responses while liveness remained available. This did not simulate a prolonged database server outage.
- The disposable PostgreSQL dump restored into a separate database. Sorted contents matched for incidents, requests, jobs, evidence and audit. No disaster recovery time guarantee follows from this same-host check.
- The CLI smoke previously used assertions that optimized Python could remove and unbounded client subprocess waits. Explicit errors and 20-second client timeouts now enforce those checks. No change to runtime policy, database schema or research code was needed.

## Measured behavior

The Windows CPU check used the two exposed smoke IDs only. The first database initialization rejected stdin as a password file before any inference. The retry used a temporary password file removed after initialization, a fresh loopback PostgreSQL 16.2 instance and the restricted app role. The [development verifier](../../../scripts/verify_replay.py) passed eight isolated scorer controls and reproduced identical fingerprints in two runs. Both scored JRA 0/2 and ECR 1/2. Individual wall times ranged from 5.44 to 7.83 seconds with peak sampled model working set 959,021,056 bytes and minimum available memory 1,340,080,128 bytes. The server stopped. Private trace SHA-256 values were a9fff9504cb39a99f705df081404d1c1a69516d6615d581d715a7004a61176b7 and 1361067da41ce8d23d744a89d58e82ba07023defdb5eb48644d0481bb7de2f5a. This integrated replay differs from CLOUD-01. No scoring or policy source was changed.

|Measurement|Observed result|
|---|---|
|CLI create, queue, two worker calls, state, evidence and audit|1,184.4 ms, one evidence entry and four audit events|
|100 serial loopback reads|Median 1.620 ms, p95 1.739 ms, maximum 2.115 ms. All request IDs distinct|
|Server during reads|0.110 CPU seconds, 84,832,256 bytes maximum sampled RSS|
|Single kind node snapshot|11.00% CPU, 1.625 GiB used on a 15.33 GiB runner|
|Injection through observation, trials 1–4|7,866 / 7,882 / 7,897 / 7,888 ms|
|Injection through adjudication, trials 1–4|17,120 / 17,133 / 17,146 / 17,132 ms|

These times include local scheduling and probe overhead. The resource snapshot is not a peak. The single-worker, single-node run preserves LOW_MEMORY concurrency limits but cannot establish performance on every small host or under concurrent production traffic.

## Detection, diagnosis and recovery

The existing seeded P04 regression reproduced the reference digest. The nearest-neighbor detector scored 297 true positives, 103 false negatives and one false positive on labeled windows (precision 99.66%, recall 74.25%, F1 85.10%). It detected 35 of 40 fault episodes, missing five pressure episodes. Fixed and SLO baselines detected 10 and 29 episodes respectively and had zero false positive windows. These are fixture results.

In each of four disposable payment-selector disruptions three HTTP 503 samples produced two alerts deduplicated into one incident. Healthy and restored controls had no alerts. The observer checked metric and trace evidence. The engineering BEDI reader linked two gateway references and abstained in all four disruptions with missing_mechanism. No successful live root cause identification is claimed.

The separately authorized broker tested a known selector correction through Argo CD. Independent receipt verification accepted three normal trials. The fourth deliberately rejected verification despite restored functionality and escalated. This tests refusal to close, not failure of the actual restoration. Broker tests also covered replay, race fencing, uncertain writes, crash boundaries and compensation. No model was permitted to authorize an action.

## Security evidence

The [initial Alpine run](https://github.com/zaidbinnaveed/Resurge/actions/runs/53309766010/job/165094044360) passed 114 tests and the recovery lab but failed the new gate with one fixable critical match per image. High counts were 18 for the app and 14 for the database. Apply distribution updates in both runtime builds and uninstall the unnecessary runtime pip package. The build uses pinned base digests with live signed Alpine package updates. Rebuilds can differ as repositories change. Compare resulting image IDs and inventories before adoption.

The [first image inventory attempt](https://github.com/zaidbinnaveed/Resurge/actions/runs/53307986690/job/165088476218) passed the lab and Python audit but failed in the new scanner step with exit 3. Stray plus signs in the curl arguments were removed. The local bootstrap initially rejected the untracked report, which was then included in the checkpoint.

The [corrected inventory at a0e1a61](https://github.com/zaidbinnaveed/Resurge/actions/runs/53308892852/job/165091337080) completed. Grype reported 2 critical and 68 high package matches in the Debian lab image and 9 critical and 117 high matches in the PostgreSQL image. Its database listed no fixed versions for those critical or high matches. These counts include repeat matches across packages. The inventory step originally reported findings without blocking CI. The new check rejects critical matches and prints high matches for review. The Alpine switch preserves major runtime versions and keeps the old volume separate.

The real server rejected anonymous reads and auditor cancellation. The isolated reader received HTTP 403 for cross-namespace pod reads and ConfigMap creation. Staging checks denied direct writes and secret access. Admission rejected four substituted revisions. Emergency stop blocked redispatch after role revocation. The workflow used ephemeral test credentials and disabled checkout credential persistence. The index secret-pattern scan passed. It covers tracked content and selected patterns only. The locked Python audit reported no known vulnerabilities or adverse statuses across 45 packages.
