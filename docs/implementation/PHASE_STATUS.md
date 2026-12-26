# Phase ledger

P00 accepted on main at [b9009c0c81ea12e79b04c488539dac5d9457881d](https://github.com/zaidbinnaveed/Resurge/commit/b9009c0c81ea12e79b04c488539dac5d9457881d). Direct empty-repository bootstrap. Local and remote SHA matched. [Bootstrap run 1 passed](https://github.com/zaidbinnaveed/Resurge/actions/runs/51933074926). Local tree 6924f14e52fda897f1b83a9f5f4a4fe96d1c6e61 passed 37 checks with zero failures or skips in one second at 10:13 UTC. This supersedes the prepublication handoff.

| Phase | Status |
|---|---|
| [P00](phases/P00-bootstrap.md) | ACCEPTED |
| [P01](phases/P01-backend-foundation.md) | ACCEPTED |
| [P02](phases/P02-replay.md) | PUBLISHED_PENDING_REVIEW |
| P03 | NOT_STARTED |
| P04 | NOT_STARTED |
| P05 | NOT_STARTED |
| P06 | NOT_STARTED |
| P07 | NOT_STARTED |
| P08 | NOT_STARTED |
| P09 | NOT_STARTED |
| P10 | NOT_STARTED |

## P01 accepted on 2026-12-26

[PR 1](https://github.com/zaidbinnaveed/Resurge/pull/1) merged with owner authorization and exact head guard 5893121a501765155a1c58ac2675646d0bba5e0f. Verified main [a8ae837db5d11e5ee3ab899e8a8ea8e86d4daa5c](https://github.com/zaidbinnaveed/Resurge/commit/a8ae837db5d11e5ee3ab899e8a8ea8e86d4daa5c) and unchanged tree b9b473591edfece2a33cf71692996734465c7073. This checkpoint supersedes the earlier pending phase report and handoff.

- Local Windows, Python 3.12.16 and PostgreSQL 16.2. Bootstrap 37 passed in 2 s. Lock, compatibility, formatting, lint, mypy, CLI and pytest passed. 13 tests in 5.27 s, 100% domain coverage. Evidence in artifacts/P00.json and artifacts/p01.xml.
- Hosted Linux, Python 3.12.3 and PostgreSQL 17 Compose. [Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51935483207) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51935483211) green. 13 tests in 3.06 s. CLI, migration, restore comparison and cleanup passed. Both suites exited 0 with no failed or skipped tests.

Resume P02 after ledger checks. Real inference and benchmark evaluation remain unverified.

## P02 branch evidence

[PR 2](https://github.com/zaidbinnaveed/Resurge/pull/2) targets main. Local and remote source 304dd4dfb0f656238ff54d33894d55dd3e87013c matched. [Hosted branch CI](https://github.com/zaidbinnaveed/Resurge/actions/runs/51953367856) passed on Linux Python 3.12.3 with PostgreSQL 17 Compose, 37 bootstrap checks, 25 tests in 2.31 s, CLI smoke, restore comparison, cleanup and dependency audit. See [local evidence](diagnostics/P02-summary.md) for Windows, PostgreSQL 16.2, actual offline inference and scoring. Review and authorized main integration remain pending.
