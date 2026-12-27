# P07-A continuation after REP-04

**Paused. Wait for explicit owner authorization.** A change of date does not authorize work. This handoff supersedes earlier status notes, including the local audit handoff. No scheduled restart.

Keep [draft PR 7](https://github.com/zaidbinnaveed/Resurge/pull/7) on `phase/p07-a-research`. The experimental reference is [bf6fb46](https://github.com/zaidbinnaveed/Resurge/commit/bf6fb4667cce79010fafd4669663f4d8ae65ce62). Later handoff documentation does not change the experiment. Preserve the original [24-case reference](https://github.com/zaidbinnaveed/Resurge/commit/0ff12478399ad7474d2790de2d61c5fdc7cc0858).

After authorization, verify branch, PR, CI and working tree. Read the [masterplan](../RESURGE_Master_Engineering_Blueprint_2026-2027.md), [ledger](../docs/implementation/PHASE_STATUS.md), [protocol](../docs/benchmark-protocol.md), [development diagnostics](../docs/implementation/diagnostics/P07-A-cloud.md) and [register](README.md). Review the four linked studies before designing another run.

|Study|Finding to preserve|
|---|---|
|[REP-01](replica-01/results.md)|Ordering improved natural-order hits from 0/4 to 2/4. Reads increased. Two calibration rollouts cannot validate confidence.|
|[REP-02](replica-02/results.md)|Partial readiness plus ordering recovered two supported answers. The direct rule matched 2/6 joint hits at lower cost.|
|[REP-03](replica-03/results.md)|Configuration checks reduced reads relative to the full arm but raised replay time. Global warning matching conflated startup and readiness events.|
|[REP-04](replica-04/results.md)|Scoped TLS reasoning got 4/6 with two abstentions. One family explains both extra hits. No broad superiority claim.|

Each study directory contains the locked plan, sanitized counters, integrity hashes, limitations and reproduction instructions. Raw live captures were transient. Keep ignored local development artifacts private. Do not overwrite failed runs or repeat prior experiments without a specific reason.

## First work after authorization

1. Identify an independent source for unfamiliar fault families and competing simultaneous failures. Exclude all exposed benchmark and rollout groups and protect reserved confirmation. Group by incident lineage, topology, workload, replica ownership and configuration. Audit duplicates, names, metadata and shortcuts before scoring.
2. Lock separate calibration and validation manifests, eligibility, sample sizes, unknown and multiple-cause scoring, thresholds, costs and paired analyses. Include slow startup, certificate and peer faults, contradictory telemetry and multiple unready pods. Avoid tuning on validation.
3. Compare the unchanged references, direct rules, strongest reproducible statistical and graph approaches, and feasible local agents under matched budgets. Retain LOW_MEMORY and the 20-step benchmark protocol. Report all-case joint accuracy, coverage, conditional risk, incorrect and unsupported decisions, applicable closure, calibration transfer, latency, reads, tokens and memory.
4. Append unique experiment IDs, source SHAs, hypotheses, configurations, ablations, outcomes, uncertainty, limitations, security checks and reproduction commands. Publish verified checkpoints with cumulative testing. Preserve negative evidence and avoid claims unsupported by independent results.

No reserved confirmatory labels, P07 freeze, frontend work or weakened remediation controls. Merge and confirmatory execution each require separate owner authorization.
