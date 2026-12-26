# P03 diagnostics | 2026-12-26

Windows 10 Pro, LOW_MEMORY CPU profile, 2609652 KiB free at preflight. Local PostgreSQL 16.2, Python 3.12.16, uv 0.14.0. No usable local Docker engine. Hosted Linux is the designated Compose and kind environment.

Resolved OpenTelemetry SDK 1.46.2 and prometheus-client 0.27.0 through the lock. Local uv audit --locked reported no known findings in 45 packages. Applied migration 004 to the prior DB. Eleven local HTTP and signal tests passed. A separate pytest invocation initially failed collection because the executable did not put the project root on the import path. Added the root to pytest configuration. The DB-backed observation test then passed. Three manifest tests passed and Bash syntax checks passed.

Raw local diagnostics stay under artifacts. The hosted workflow runs bash scripts/check-p01.sh --lab. Verify target revision, resource usage, real RBAC and packet denials, Prometheus exemplars, outage escalation, restored transaction and cleanup from job logs. No live cluster ran on this laptop.

Initial Windows regression exited 0. Ruff checked 30 files and mypy checked nine source modules. pytest -W error passed 40 tests in 12.56 s with zero skipped or failed and full domain branch coverage. CLI replay succeeded. Eight isolated scorer controls passed. Two repeated real CPU replays produced equal traces, metrics and token counts. See artifacts/verify-aab6f60c68804a8fbe8fad3ba6d3b1cb.json. These remain development runs.

## Integration attempts

- [Run 12](https://github.com/zaidbinnaveed/Resurge/actions/runs/51955760974) stopped at the write denial check. Shell text matching discarded the response. The original status is unknown. Replaced it with HTTPS status and Kubernetes Status validation plus five controls.
- [Run 13](https://github.com/zaidbinnaveed/Resurge/actions/runs/51956185704) timed out with Redis in ImagePullBackOff. Pinned the same release by digest on Docker Hub and added infrastructure events.
- [Run 14](https://github.com/zaidbinnaveed/Resurge/actions/runs/51956989829) rejected a traceback separator during restored signal parsing. The exact transport exception was unconfirmed. Count peer disconnects separately and suppress raw invalid input in validation errors. Other malformed signals still fail.
- [Run 15](https://github.com/zaidbinnaveed/Resurge/actions/runs/51957681895) saw an unexpected restored HTTP response and payment readiness timeout. The probe did not record the status. Added status diagnostics, checked endpoint removal and readiness, and bounded concurrency at four handlers per service so an idle socket cannot monopolize the server. Added idle client and broken pipe regressions.

## Validated source f9f792a1c343567ea0795df518631e988f2def55

Windows passed 37 bootstrap checks, Ruff on 32 files, mypy on nine modules, 47 tests in 14.31 s, 100% domain branch coverage and CLI replay. See artifacts/p03.xml. The repeated CPU comparison at 370fe9f passed eight controls and matched again (artifacts/verify-6682744e050c429d9967a63fef150274.json). Replay code and P02 results remain unchanged. Repeatability includes incorrect diagnoses.

[Hosted run 16](https://github.com/zaidbinnaveed/Resurge/actions/runs/51958397527) passed bootstrap, PostgreSQL 17 integration, 47 tests in 3.70 s, CLI replay and disposable kind. Argo synced the source twice. Cross-namespace GET and ConfigMap POST returned 403. Both direct payment attempts timed out while gateway transactions succeeded. Three targets correlated before and after recovery. Healthy and restored observations each recorded one finding. Payment isolation escalated with zero evidence. At teardown the node used 10.30% CPU and 1.605 GiB RAM with 80 GiB free on the runner filesystem. Cluster and Compose cleanup passed.
