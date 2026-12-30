# Cloud-OpsBench reference selection | P07-A handoff

**Selected 2026-12-30. Reserved execution is not authorized.** This fixes the policy identity for a single subsequent P07 lock. It is not a held-out manifest or a claim of independent results. See [scope decision](../docs/adr/0008-release-scope.md), [development report](consolidation.md) and [benchmark protocol](../docs/benchmark-protocol.md).

## Immutable reference

Use the [original source tree](https://github.com/zaidbinnaveed/Resurge/tree/0ff12478399ad7474d2790de2d61c5fdc7cc0858) from [CLOUD-01](cloud-01.csv). Git blob IDs below distinguish the original policy from later replica support on the research branch.

|Role|Recorded identity|
|---|---|
|Investigation|[p07a_policy.py](https://github.com/zaidbinnaveed/Resurge/blob/0ff12478399ad7474d2790de2d61c5fdc7cc0858/scripts/p07a_policy.py) at 8d0f06cd8466a13d4d3c9c9969f0deac68e4b491|
|Reader, submission and scorer boundary|[p07a.py](https://github.com/zaidbinnaveed/Resurge/blob/0ff12478399ad7474d2790de2d61c5fdc7cc0858/scripts/p07a.py) at 06dabe263f2011933820df3106639004a3335bef|
|Isolated development scorer|[score_replay.py](https://github.com/zaidbinnaveed/Resurge/blob/0ff12478399ad7474d2790de2d61c5fdc7cc0858/scripts/score_replay.py) at bcb64c4d435273f78ba190fb9363b94ebf8dd050|
|Local ReAct adapter|[p07a_models.py](https://github.com/zaidbinnaveed/Resurge/blob/0ff12478399ad7474d2790de2d61c5fdc7cc0858/scripts/p07a_models.py) at 90e89e2f9d683723a40c64356b3e2e984452daaf|
|Candidate|CLOUD-01-12, hybrid. Deterministic route and mechanism checks with relative latency fallback. Submit the first available prediction. No model assistance.|
|Primary comparator|CLOUD-01-11, relative. Retain enhanced account checks and latency ranking without route mismatch logic. Strongest nonidentical deterministic alternative by development JRA.|
|Secondary selective analysis|CLOUD-01-13, gate-hybrid. Same ranking, submit only with one finding and at least two distinct supporting facets. No new thresholds.|
|Secondary external comparator|Pinned upstream skill-free ReAct where feasible. [Harness digests](manifests/react.json) and [low-memory assets](manifests/low-memory.json). Record feasibility before access. No alternative model or training.|

The [development manifest](manifests/development.json) pins upstream a38ef39616e1d1dfaa497948eb140ce5d58223cc and scorer source hashes. The [cache digests](manifests/p07a-observations.csv) and [annotation digests](manifests/p07a-evaluator.json) identify development only. Both the runner and the isolated scorer enforce the development split. Never replace those files or present the existing commands as a confirmatory runner. A separate manifest-bound evaluation adapter must preserve policy behavior and scorer parity before lock.

## P07 decision boundary

**Independence unverified.** [ADR 0004](../docs/adr/0004-local-replay.md) reserves the remaining cases after selecting two per system/category stratum. The repository contains no verified disjoint reserved Cloud-OpsBench manifest or incident-lineage audit. Different case names alone do not establish separation. The 24 development snapshots include d14 and d22. Exclude all 24 and connected configurations, prior smoke, tuning, calibration and other exposed lineages. A trusted split review must check normalized duplicate caches, common incident templates, fault families, deployment configurations and related workload variants without disclosing reserved material to the policy or developers. Record exclusions, remaining independent groups and sanitized digests. No reserved data were inspected during consolidation.

**Before approval**, publish the eligible manifest commitment, source and evaluator hashes, exact adapter, tool registry, scoring parity tests, eligibility and missing-data rules, resource ceiling and stop conditions. If independence, permitted access or parity cannot be established, report the blocker. No reuse of development data. No claim of unexposed cases until verified.

**Proposed primary contrast** under the revised directive is paired all-case top-one JRA of hybrid minus relative. This replaces the earlier same-model ReAct-first proposal because both selected ranking arms are deterministic. Retain official upstream ReAct as an external comparison if the prespecified resource limit permits. Use identical namespace-only input, cached observations, source availability, hardware allocation, interaction cap of 20 including submission and scoring definitions. The deterministic reader permits at most 19 tool reads. No evaluator labels, categories, golden paths, intervention metadata or live cluster access in inference. Preserve official performance-category handling within the isolated scorer. Keep ReAct parser behavior. Record cold versus cached cost separately. The development ReAct time cannot establish the reserved compute requirement.

**Predeclare before the one run** the final group definition, denominator, practically meaningful effect, power limits and treatment of too few independent groups. Follow the existing paired group bootstrap plan for 95% uncertainty, resampling whole independent lineages together across arms. Specify seed and draws in the lock. Report component and mechanism accuracy, official ECR, coverage, incorrect submissions, conditional accuracy, tool calls, invalid steps, latency, CPU, memory and applicable model tokens. Include abstentions, malformed outputs and timeouts in all-case denominators. Report the original gate separately. Keep secondary contrasts descriptive unless multiplicity control is locked. No post-result optimization. An inconclusive result is not equivalence.

Obtain explicit owner approval of the exact lock before accessing or executing reserved cases. A feasibility failure or a negative result ends this research route. Follow [ADR 0008](../docs/adr/0008-release-scope.md) for release gates.
