# Phase ledger

P00 accepted on main at [b9009c0c81ea12e79b04c488539dac5d9457881d](https://github.com/zaidbinnaveed/Resurge/commit/b9009c0c81ea12e79b04c488539dac5d9457881d). Direct empty-repository bootstrap. Local and remote SHA matched. [Bootstrap run 1 passed](https://github.com/zaidbinnaveed/Resurge/actions/runs/51933074926). Local tree 6924f14e52fda897f1b83a9f5f4a4fe96d1c6e61 passed 37 checks with zero failures or skips in one second at 10:13 UTC. This supersedes the prepublication handoff.

| Phase | Status |
|---|---|
| [P00](phases/P00-bootstrap.md) | ACCEPTED |
| [P01](phases/P01-backend-foundation.md) | ACCEPTED |
| [P02](phases/P02-replay.md) | ACCEPTED |
| [P03](phases/P03-lab.md) | ACCEPTED |
| [P04](phases/P04-detection.md) | ACCEPTED |
| [P05](phases/P05-bedi.md) | ACCEPTED |
| [P06](phases/P06-broker.md) | ACCEPTED |
| [P07-A](phases/P07-A.md) | [Consolidated](../../research/consolidation.md) and merged through [PR 7](https://github.com/zaidbinnaveed/Resurge/pull/7). [Scope frozen](../adr/0008-release-scope.md). |
| P07 | [INELIGIBLE](../../research/p07-disposition.md). Owner accepted closure. No independent result. |
| [P08](phases/P08-validation.md) | [Accepted](diagnostics/P08-acceptance.md) and merged through [PR 8](https://github.com/zaidbinnaveed/Resurge/pull/8). Eleven high package matches accepted solely for the mitigated, isolated educational demo. |
| [P09](phases/P09-demonstration.md) | [Accepted](diagnostics/P09-acceptance.md) and merged via [PR 9](https://github.com/zaidbinnaveed/Resurge/pull/9). CLI and API scope. |
| [P10](../delivery/release.md) | Release package v0.1.0. The verified main tag is the final checkpoint. |

## P07-A | Owner-approved consolidation | 2026-12-30

[Input checkpoint ffe6620](https://github.com/zaidbinnaveed/Resurge/commit/ffe662085b97af4f447ad78fc227c72ce78b3d87) passed [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/52726150688) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/52726150401). The [register](../../research/README.md) preserves the pre-freeze record. EVID-02 implementation and acquisition cancelled. No experiments repeated or runtime changes. See [consolidation checks](diagnostics/P07-A-consolidation.md). Earlier status entries below are historical.

## P07-A | EVID-01 | 2026-12-30

Protocol 9b2fe7a and sealed captures aacd660. [Results](../../research/evid-01/results.md) and [cumulative diagnostics](../../research/evid-01/diagnostics.md). No superiority. BEDI missed six masked timing cases relative to adaptive direct. Validation retired. Stop for review on draft PR 7. [EVID-02 feasibility review](../../research/evid-02/feasibility.md) completed under limited authorization. [Candidate protocol](../../research/evid-02/protocol-candidate.md) awaits owner review. Acquisition and scoring blocked. P07-A remains paused. The prior pauses below are historical. P07 confirmation remains sealed.

## P07-A pause following REP-04

Experimental checkpoint `bf6fb4667cce79010fafd4669663f4d8ae65ce62` is published on [draft PR 7](https://github.com/zaidbinnaveed/Resurge/pull/7). [Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/52155259789) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/52155259877) passed. The [register](../../research/README.md) preserves all four iterations and adverse findings. Next work requires explicit owner authorization. P07 remains unfrozen.

## P07-A resumed | replica and event transfer controls

Owner resumed after the pause at 0ff12478399ad7474d2790de2d61c5fdc7cc0858. Retain that baseline and all 24 development cases as exposed. [Experiment register](../../research/README.md) records four fresh disposable Kubernetes studies, including failures. [REP-04](../../research/replica-04/results.md) closed this series at four correct, two abstentions and zero wrong among six deployments, versus two correct and four wrong for the original warning rule. Gates and scores from the different datasets are separate. The final experiment reproduced familiar mechanisms. Broader generalization, robust independent calibration and superiority remain unproven.

Next use fresh incident groups with independently verified service identities, matched strong competing rules and diverse failure causes. Exclude all exposed groups, check replica ownership and suffix ambiguity, and test temporal conflicts, slow startup and TLS peer failures. No more fitting on REP-01 through REP-04. Independent benchmark eligibility and stronger local model hardware remain open. Keep PR 7 draft, P07 unfrozen and reserved labels isolated. No frontend or recovery permission changes.

## P07-A development replay | 2026-12-27 Karachi

[Draft PR 7](https://github.com/zaidbinnaveed/Resurge/pull/7) remains open. Combined ranking achieved 22/24 joint hits with seven submissions below the internal evidence threshold. Requiring support gave 17/24 joint hits with zero wrong answers and seven abstentions. Strongest ablation 21/24. See [methods, adverse results and limitations](diagnostics/P07-A-cloud.md). No held-out scoring, action path, merge or phase acceptance.

## P07-A development audit | 2026-12-27 Karachi

Owner directive opens Research Rehabilitation and Algorithm Optimization. See [failure analysis and roadmap](phases/P07-A.md) and [literature](../benchmark-protocol.md). No freeze. First unconfigured pytest attempt failed with fixture errors and Windows temporary directory access denied. Rerun on the disposable PostgreSQL 16.2 fixture passed 95 tests in 37.48 s with domain coverage 100%, lint, format and strict typing green. Database stopped. Hosted integration pending. No runtime or authorization changes.

## P06 engineering acceptance | 2026-12-27 Karachi

Owner authorized [PR 6](https://github.com/zaidbinnaveed/Resurge/pull/6) at 1135b94b5945c89fb63f3b7dca9b45bb77c01023. Checks 51997884296 and 51997884389 passed immediately before the guarded merge. Verified [main 3d880eadb0f0a78dd0d2e7ea289912660c47e502](https://github.com/zaidbinnaveed/Resurge/commit/3d880eadb0f0a78dd0d2e7ea289912660c47e502) with parents 7d22074bf1daba297d350e74a746dd53cc8c1cd8 and approved head, identical tree 50ebcd913b00df7f3196fe4e6f5bcdff7bededeb. This supersedes the pending note below.

[Main bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51998715644) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51998715608) passed. Linux 95 tests in 9.69 s. Three verified disposable recoveries took 17.117, 17.136 and 17.125 s. The forced rejection escalated after 17.143 s despite restored receipts. Four revision substitutions denied, stop blocked redispatch, cleanup and 45-package audit passed. Only the authorized fixture triggered restoration. All four BEDI abstentions remained separate.

Windows 95 tests in 33.77 s (artifacts/p06-merge.xml), eight scorer controls, lint, formatting and strict typing passed. Both CPU replays escalated again with zero joint accuracy. Prior [limitations and failed attempts](diagnostics/P06-summary.md) remain unchanged. Stop at P06.

## P06 published for review

[PR 6](https://github.com/zaidbinnaveed/Resurge/pull/6) targets main. First verified live source a917cb2e794bc9cc209ecf29eae6cf1ffe863ecc, [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51997102327) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51997102339). [ADR 7](../adr/0007-lab-broker.md) and [diagnostics](diagnostics/P06-summary.md) describe the trust boundary, failed integration and research limitations. Final head checks and separate merge authorization required.

## P05 engineering acceptance | 2026-12-27 Karachi

Owner authorized PR 5 at 6e17c9e2ca0b8373b9634c953255de541ff5439a. Checks 51994633293 and 51994633283 passed immediately before guarded merge. Verified [main 2a99546fb5b7ff4348eaa1586ce501446d83d467](https://github.com/zaidbinnaveed/Resurge/commit/2a99546fb5b7ff4348eaa1586ce501446d83d467) with parents 3ff307b382e77ac8560343f1e912b4d8fb8dc870 and approved head, identical tree e60689317d68ba374ebbcd96063603800ef0adde. Supersedes pending review below.

[Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51995285283) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51995285352) passed. Linux 65 tests in 9.93 s, two HTTP 403 denials, grounded abstention, escalation, recovery, restore comparison, cleanup and clean 45-package audit. Windows 65 tests in 16.57 s, eight scorer controls, lint, formatting and types passed. See artifacts/p05-merge.xml. Both CPU replays escalated again with missing_mechanism, JRA zero and ECR 0/1 respectively. [Negative results](diagnostics/P05-summary.md) stand. Scientific hypothesis unproven.

## P05 published for review

[PR 5](https://github.com/zaidbinnaveed/Resurge/pull/5) targets main. Local and remote source 7dcded4e0dd953d6f52b4d317202f00a9b7a9d80 matched. [Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51994166900) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51994166958) succeeded. See [negative development results](diagnostics/P05-summary.md) and [ADR 6](../adr/0006-bedi.md). Await owner authorization before merging.

## P04 accepted on 2026-12-26 UTC

Owner authorization supersedes the earlier pending note below. PR 4 checks 51991323270 and 51991323210 passed at guarded head d4f1e0a2639a86b63b9fa3f0ef36213bb6b3e2ce. Verified [merge 071683a6c8164b5c4adff2b1aadf28c94e50764a](https://github.com/zaidbinnaveed/Resurge/commit/071683a6c8164b5c4adff2b1aadf28c94e50764a) with parents d5818f82b2eaf2ccd1f10b6f70ed0028e52f5e15 and guarded head, identical tree f24a28bb8918151304cbf1963a968e63d45a76a0.

[Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51992081231) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51992081184) passed. 61 tests in 10.00 s, two denied observer operations, one escalation, restored receipts, cleanup and clean 45-package audit. Retain all [iterations and limitations](diagnostics/P04-summary.md), including five missed pressure incidents and one synthetic false start. All methods tied on severe local fixtures. Only outage ran in kind.

## P04 published for review

[PR 4](https://github.com/zaidbinnaveed/Resurge/pull/4) targets main. Local and remote source 1eeb16d7a7d3e8ea1081ac71a0d57c6b57c4a5d9 matched. [Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51990853132) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51990853078) succeeded. See [diagnostics](diagnostics/P04-summary.md). No merge authorization for P04.

## P03 accepted on 2026-12-26

Owner authorized [PR 3](https://github.com/zaidbinnaveed/Resurge/pull/3) guarded at 762f4b911142fcec6626de9a3e69770b0ac25858. Runs 51958947070, 51958947004 and 51958924893 passed. Verified [main merge](https://github.com/zaidbinnaveed/Resurge/commit/b78f29fb06348c68a1e6baedc5cc0f8ed11655b9) parents a9761c7c9f4b376c79abb0e8aac2a3d493250974 and guarded head, identical tree 4b1a64ce479bae8bac4328f0c2ee6d4581d8d220.

[Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51989015585) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51989015530) succeeded on that merge. 47 passed in 3.46 s. Lab, restore comparison and dependency audit passed. Logs confirm kind node and Compose container, network and volume removal. [Windows evidence and prior failed integrations](diagnostics/P03-summary.md) retained unchanged. This supersedes pending review notes.

## P01 accepted on 2026-12-26

[PR 1](https://github.com/zaidbinnaveed/Resurge/pull/1) merged with owner authorization and exact head guard 5893121a501765155a1c58ac2675646d0bba5e0f. Verified main [a8ae837db5d11e5ee3ab899e8a8ea8e86d4daa5c](https://github.com/zaidbinnaveed/Resurge/commit/a8ae837db5d11e5ee3ab899e8a8ea8e86d4daa5c) and unchanged tree b9b473591edfece2a33cf71692996734465c7073. This checkpoint supersedes the earlier pending phase report and handoff.

- Local Windows, Python 3.12.16 and PostgreSQL 16.2. Bootstrap 37 passed in 2 s. Lock, compatibility, formatting, lint, mypy, CLI and pytest passed. 13 tests in 5.27 s, 100% domain coverage. Evidence in artifacts/P00.json and artifacts/p01.xml.
- Hosted Linux, Python 3.12.3 and PostgreSQL 17 Compose. [Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51935483207) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51935483211) green. 13 tests in 3.06 s. CLI, migration, restore comparison and cleanup passed. Both suites exited 0 with no failed or skipped tests.

Resume P02 after ledger checks. Real inference and benchmark evaluation remain unverified.

## P02 branch evidence

[PR 2](https://github.com/zaidbinnaveed/Resurge/pull/2) targets main. Local and remote source 304dd4dfb0f656238ff54d33894d55dd3e87013c matched. [Hosted branch CI](https://github.com/zaidbinnaveed/Resurge/actions/runs/51953367856) passed on Linux Python 3.12.3 with PostgreSQL 17 Compose, 37 bootstrap checks, 25 tests in 2.31 s, CLI smoke, restore comparison, cleanup and dependency audit. See [local evidence](diagnostics/P02-summary.md) for Windows, PostgreSQL 16.2, actual offline inference and scoring. See the acceptance record below.

## P02 accepted on 2026-12-26

Owner authorized [PR 2](https://github.com/zaidbinnaveed/Resurge/pull/2) at guarded head 6178483ad459e59d6725a516e7ce6421ab4fc33a. Verified merge [855d536ea249f6b5c7d632f06b88079691d2dc85](https://github.com/zaidbinnaveed/Resurge/commit/855d536ea249f6b5c7d632f06b88079691d2dc85), identical source tree c497bdb7f77c5d1f0ecf7c333ab8c320b9cd930d. This supersedes pending review notes.

- Windows, Python 3.12.16, PostgreSQL 16.2. Bootstrap 37 passed in 2 s, pytest 25 passed in 8.09 s, lint, formatting, types and CLI passed. Eight scorer controls passed. Two fresh CPU replays matched each other and the earlier trace hashes. d14 took 3.220 and 3.026 s, d22 took 2.983 and 2.957 s. Both missed joint diagnosis. Earlier latencies and two exhausted ReAct budgets remain in [the unchanged report](diagnostics/P02-summary.md). The development manifest byte digest changed solely through Git CRLF to LF normalization, verified by reproducing the earlier hash and comparing parsed content. Local evidence in artifacts/p02-merge.xml and artifacts/verify-c2674562e18a4957b9579c7965c4802a.json.
- Hosted Linux, PostgreSQL 17 Compose. [Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51954316852) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51954316793) succeeded. 25 passed in 2.56 s with CLI, restore and teardown. Zero skipped or failed tests. No hosted model run.
