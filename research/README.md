# RESURGE research register

**Owner accepted [P07 closure](p07-disposition.md) on 2027-01-02.** Independent confirmation is ineligible. The [development reproduction](p07_verify.py) verifies historical totals only.

**P07-A consolidated on 2026-12-30.** [Owner-approved scope freeze](../docs/adr/0008-release-scope.md) and [research report](consolidation.md). EVID-01 remains the last executed experiment. EVID-02 is cancelled. The entries below preserve historical decisions.

## Consolidation | ffe6620 to owner review

[Reference selection](p07-reference.md) retains CLOUD-01-12 hybrid, CLOUD-01-11 relative and CLOUD-01-13 gate-hybrid. The 91.67% JRA is development only. Machine learning superiority was not demonstrated. No experiments repeated. Confirmation requires an independent manifest, a separate evaluation lock and owner approval.

Append new identifiers and corrections. Preserve original outcomes and distinguish development, calibration, independent validation and owner-authorized confirmation. A commit identifies the source or the earliest available recording checkpoint for retrospective entries. No retroactive claim of preregistration.

## Experiment index

|ID and commit|Question and configuration|Measurement, limitation and decision|
|---|---|---|
|REPLAY-01 · 304dd4dfb0f656238ff54d33894d55dd3e87013c|Can structured Qwen localize d14 and d22 from two reads?|0/2 joint in both repeats. Closure 0 and 1. Reject symptom copying. [P02](../docs/implementation/diagnostics/P02-summary.md)|
|REACT-01 · 304dd4dfb0f656238ff54d33894d55dd3e87013c|Does 4096 context fit upstream prompts?|TrainTicket failed before generation. Retain failed probe.|
|REACT-02 · 304dd4dfb0f656238ff54d33894d55dd3e87013c|Does 6144 fix the two-step probe?|Both repeated queries and exhausted budget. 0 joint. Larger context alone insufficient.|
|DET-01 · 1eeb16d7a7d3e8ea1081ac71a0d57c6b57c4a5d9|Can nearest neighbors improve detection? Seed 410 slow traffic.|Fixed/SLO/ML F1 .371/.701/.875. Workload confounding, revise.|
|DET-02 · 1eeb16d7a7d3e8ea1081ac71a0d57c6b57c4a5d9|Add fast traffic, seed 411.|F1 .367/.675/.830. Coupled scenarios, rebalance.|
|DET-03 · 1eeb16d7a7d3e8ea1081ac71a0d57c6b57c4a5d9|Train on healthy windows, seed 411. Test balanced blocks, seed 412.|F1 .367/.667/.851. One ML false start, simulation only. [Detection protocol](../docs/implementation/diagnostics/P04-summary.md)|
|VOTE-01 · 7dcded4e0dd953d6f52b4d317202f00a9b7a9d80|Do two channel votes support confidence? Seeds 501/502, 2000 each.|.886 estimated reliability, conditional Brier .11577. No real calibration inference.|
|BEDI-01 · 7dcded4e0dd953d6f52b4d317202f00a9b7a9d80|Compare fixed, rule, graph, signature, cost and v1 on d14/d22.|Every arm 0/2 joint. V1 accepted duplicated symptoms. Reject gate.|
|BEDI-02 · 7dcded4e0dd953d6f52b4d317202f00a9b7a9d80|Require specific mechanism and distinct evidence.|0/2 answered. Narrow gate loses coverage. [P05](../docs/implementation/diagnostics/P05-summary.md)|
|SIM-01 · 1135b94b5945c89fb63f3b7dca9b45bb77c01023|Does graph selection improve over fixed? Fit 601, test 602.|341 vs 217 correct of 1600. Graph abstains 1251 times. Limited coverage.|
|SIM-02 · 1135b94b5945c89fb63f3b7dca9b45bb77c01023|Reverse propagation, seed 603.|233 vs 286. Direction sensitivity confounded by seed. [P06](../docs/implementation/diagnostics/P06-summary.md)|
|AUDIT-01 · 5a6472601cb4943dc4b507a820c641ce03fe4add|Measure listing eligibility on 24 development caches.|14 empty sets. Broaden discovery. No labels used in census.|
|SIM-03 · 5a6472601cb4943dc4b507a820c641ce03fe4add|Transpose supplied edges on seed 602.|303 lost, 195 gained. Reject unconditional trust. [Audit](../docs/implementation/phases/P07-A.md)|
|SIM-04 · 1ebb7a402a42a862f7411eaf5b4c3a2e0b35f02f|Split or switch two reads on 602 and 603.|244/324 and 135/169 errors vs 8/8. Reject unconfirmed fallback.|
|SIM-05 · 1ebb7a402a42a862f7411eaf5b4c3a2e0b35f02f|Early rejection under four reads.|Graph hits 744/621 vs 645/510. Fixed adaptive wins under reversal. [Full matrix and replay](../docs/implementation/diagnostics/P07-A-search.md)|
|CLOUD-00A · 0ff12478399ad7474d2790de2d61c5fdc7cc0858|Test graph ordering on 24 cases.|All tied fixed at 18. Invalid multiline parsing. Preserve and supersede.|
|CLOUD-00B · 0ff12478399ad7474d2790de2d61c5fdc7cc0858|Check category-independent scorer ingestion.|Fixed ECR 17/24 fell to 15/24 after restoring performance rule. Use corrected scores only.|
|CLOUD-01-01 through 20 · 0ff12478399ad7474d2790de2d61c5fdc7cc0858|[Per-arm register](cloud-01.csv), 20 steps, typed mechanisms, ablations, masking and matched Qwen.|[Counters and costs](p07a-development.csv). Combined 22/24, gated 17/24. Best ablation 21/24. No superiority claim.|
|REP-01 · 4bd0aa0f1e4791b7bc3baac679f0f6e43ee09436|[Locked rollout plan](replica-01/plan.json). Test invariance to healthy replica position.|[Measurements and adverse findings](replica-01/results.md). Separate kind experiment.|
|REP-02 · 5e37e28d962fe70c71496bfe647a32085e10d60f|[Plan](replica-02/plan.json). Does checking partial readiness improve gated recall?|[Evidence](replica-02/results.md). Two supported hits versus zero for ordering alone. Same two joint hits as the direct rule with 46 extra reads. Reject efficiency claim.|
|REP-03 / ef913eda21b2d05db76ccbdd07b0ccee00364167|[Plan](replica-03/plan.json). Can warning and YAML checks cut reads after a startup probe?|[Results](replica-03/results.md). Same 2/6 hits with 18 versus 58 reads, but higher CPU wall time. Warning histories conflate events.|
|REP-04 / e0c1656d94f7301ffa280f2f28d73ea4ecbc5ae1|[Plan](replica-04/plan.json). Test same-event and TLS extraction independently.|[Ablation](replica-04/results.md). Four of six correct versus two, both misses withheld. One family explains all gains. Retain the specialist only for research.|

## Methods and integrity

- [Benchmark policy and citations](../docs/benchmark-protocol.md), [original algorithm and information gain](../docs/adr/0006-bedi.md), [data boundary](../docs/adr/0004-local-replay.md) and [broker controls](../docs/adr/0007-lab-broker.md).
- [Development selection](manifests/development.json), [cache hashes](manifests/p07a-observations.csv), [evaluator hashes](manifests/p07a-evaluator.json), [ReAct pins](manifests/react.json), [model parameters](manifests/low-memory.json). No reserved labels, raw traces or credentials in Git.
- [CLOUD-01 reproduction, uncertainty and limitations](../docs/implementation/diagnostics/P07-A-cloud.md). Screen score per pair is the maximum matching rule weight. Direct mechanism findings precede fallback ranking. Relative latency uses max(current / max(1 ms, normal)). The gate requires a single finding with at least two distinct facets. It estimates no probability. Version-specific constants live in the referenced scripts.
- Before a new evaluation, record eligibility, grouped assignment, duplicate checks, metrics, resource limits, planned contrasts and rejection criteria. Lock source before measuring. Retire exposed validation groups from further independent claims. Each follow-up must append its ID, SHA, hypothesis, configuration, outcomes, costs, failures, limitations and retention decision. Confirmatory data remain inaccessible during optimization. No research prediction authorizes remediation.

## LEARN-01 | 2026-12-29 | 7d83f20215328e618465a082eb0e161e7f344bb6

[Plan](learn-01/plan.md) and [diagnostics](learn-01/results.md). Reject learned metric fusion for transfer. Selected joint hits 25/125 against 30/125. Sock Shop is exposed.

## LEARN-02 | 2026-12-29 | 138edfc3510975917c2b15801932db2c00524adb

[Plan](learn-02/plan.md) and [diagnostics](learn-02/results.md). Two-stage logit 46/125 against anomaly 31/125 on Train Ticket. Lower bound negative, calibration unreliable. Reject promotion and retire TT. SS contributes exposed development-side data only.

## LEARN-03 | 2026-12-29 | 0403f53be19532b0067970622266e77139431b59

[Protocol](learn-03/plan.md) and [diagnostics](learn-03/results.md). Enriched global logit 16/24 versus client-only 12/24 in a shifted disposable fixture. Boost 22/24 exploratory. Constant confidence failed. Retain instrumented research only, no promotion. All 24 batches exposed.

## LEARN-04 | 2026-12-29 | 911f39658cc1e25e4dd7ac09b2f544652bd13276

[Design](learn-04/plan.md) and [diagnostics](learn-04/results.md). Boost plus refusal check 26/30 against 29/30 direct. Adaptive matched random at 20/30 with higher latency. Reject learning superiority and confidence gate. All 40 batches exposed.

## LEARN-05 | 2026-12-29 | 88affd08fc2baa366ba2ac5ef897b398c79e2db2

[Protocol](learn-05/plan.md) and [results](learn-05/results.md). Selective 94/144 versus direct 95/144, preassigned difficult subset 62/108 versus 64/108. Opposite platform effects. Noninferiority and improvement criteria missed. Reject promotion and retire both validation cohorts.

## LEARN-06 | 2026-12-30 | 9b6416e

[Protocol](learn-06/plan.md) and [results](learn-06/results.md). Matched Windows and Linux workloads reproduced the transport divergence. Targeted 98/144 versus corroboration 106/144, challenge 66/108 versus 74/108. All gates for practical coverage failed. Retire validation and stop training.

## EVID-01 | 2026-12-30 | 9b2fe7a protocol, aacd660 observations

[Protocol](evid-01/plan.md), [results](evid-01/results.md), [diagnostics](evid-01/diagnostics.md) and [replay](evid-01/reproduction.md). Six Linux jobs with two new applications. BEDI 95/132 joint versus 101/132 for enhanced and adaptive direct. Zero observed false alarms and false healthy, 13 unknown and 24 unresolved faulty. Coverage missed the locked gate. All cases retired. Stop for owner review. Learning superiority remains unsupported. The Cloud-OpsBench development scores, LEARN-06 and EVID-01 have different populations and scoring contracts. Never pool them.

## EVID-02 | Proposal only | 2026-12-30

[Substitutable corroboration under incomplete telemetry](evid-02/proposal.md). P07-A remains paused. No protocol lock, implementation, acquisition, evaluation or training. Owner review required before feasibility work. EVID-01 remains the last completed checkpoint.

## EVID-02 | Feasibility review only | 2026-12-30

[Assessment, source pins and research citations](evid-02/feasibility.md) and [candidate protocol for owner approval](evid-02/protocol-candidate.md). Four source lineages identified. Missing independent witnesses, unconfirmed reviewers, workload and budget risk block launch. Candidate M is a proposed machine-checked screen only. No new experiment, implementation, validation or freeze. EVID-01 remains the last completed experiment.
