# EVID-02 | Substitutable corroboration under incomplete telemetry

**Proposed for owner review, 2026-12-30. P07-A remains paused.** This document authorizes no implementation, acquisition, evaluation or training. It is a design for a bounded development study. No protocol has been locked and no validation records have been opened.

## Decision to investigate

Preserve [EVID-01 at 61014bd](https://github.com/zaidbinnaveed/Resurge/blob/61014bdb8fee2b919ee46ada1f48f8ea2b5e8b70/research/evid-01/results.md). BEDI submitted 95/132 (71.97%), below 75%. Adaptive direct submitted 101/132 at the same 703 reads. All submitted answers were correct in that setting. Superiority was unsupported. The six losses with missing application timing motivate a question only. No retired examples, distributions, traces or threshold searches enter this proposal.

Can a separate observer establish that the **affected request actually waited for its dependency**, while excluding local delay as a sufficient alternative? A slow probe on the same host can be incidental. The principal falsification case is a local queue stall concurrent with a slow peer outside the affected request path.

## Evidence contract proposed before any data collection

Separate state from attribution. HEALTHY requires positive scoped liveness, readiness, correct readback, healthy required dependencies and in-bound performance for all replicas in the defined window. FAULTY requires a corroborated functional failure or repeated client breach independently reproduced by a witness. Otherwise return UNKNOWN. A confirmed breach with uncertain attribution remains FAULTY with unresolved cause. Do not convert missing sensors into normal values, faults or successful submissions.

Every attribution must satisfy the same obligations on both original and substitute paths.

1. Bind the failed or slow transaction to the correct namespace, replica, operation, route revision and request ID. Verify the dependency edge from actual dispatch and receipt. Service names and temporal proximity alone do not bind an edge.
2. Establish abnormal impact independently of the timer. Use a separate client and a bounded functional challenge against the same operation. Validate monotonic intervals and clock uncertainty. Require the proposed mechanism to precede completion and account for the breach on the critical path.
3. Require two independent generating sources for the mechanism, separate from the symptom. Count a span, its log export and a derived metric once. Track collection failures, shared clocks, parent events and transformations. Never substitute a channel with an alias or an imputed value.
4. Test competing explanations. Use interval bounds including clock error. For a sole cause, require the upper bound on elapsed time after subtracting its verified blocking interval to be within the declared service objective, with other stages independently in bounds. Reject overlapping intervals with indeterminate attribution. Do not add nested durations. For serial dual faults, require both independently abnormal stages and evidence of both contributions. Return the exact supported set or leave the mechanism unresolved.
5. Only an unavailable or explicitly invalid source may trigger substitution. Preserve the failure reason. A valid contradictory measurement must never be discarded as missing. Use one targeted independent check to resolve scope, ordering or integrity. If two valid, in-scope accounts still disagree, withhold the contested cause.

|Claim|Ordinary evidence|Permitted alternative when one source is missing|Veto example|
|---|---|---|---|
|Blocking dependency delay|Application outbound interval plus peer-side request receipt and service interval|Independent per-request relay dispatch and response interval plus peer-side processing interval and verified synchronous wait|Fast affected exchange despite a slow background probe, asynchronous nonblocking dispatch or unmatched receipt|
|Local queue delay|Application enqueue/dequeue interval plus independently recorded worker availability|Broker admission and delivery timestamps plus separate worker lifecycle observations bound to that job|Normal dispatch, evidence derived from the same queue event or unbounded clock skew|
|Local execution delay|Worker stage timer plus independent supervisor timing|Independent operation boundaries and a process-local execution witness excluding peer wait and queue residence|Elapsed time alone, global utilization, or no reliable way to exclude blocking I/O|

If the application cannot supply a genuinely independent substitute, record the unsupported capability before lock. Do not invent a surrogate. A timeout never establishes refusal. Model scores, votes or high margins cannot satisfy a missing obligation. Preserve a per-claim ledger of original, missing, substituted, supporting, refuting and rejected evidence IDs with validity windows.

## Fresh design and upper limits

After separate authorization, screen four independent application codebases, preferably maintained outside this project. Candidate workload classes are synchronous inventory lookup, durable job processing, fan-out aggregation and transactional document retrieval. Require distinct implementations with both a local stage and a verified blocking dependency. Reject wrappers over the same generator. Pin licenses, revisions, topology, images and instrumentation overhead. Use separate disposable hosted deployments with current permissions only. No privileged tracing or changes to existing network policy. If an observation requires extra privileges, declare it unavailable.

Use a separate toy development fixture for contract tests only. Reserve all four applications as complete groups. Two fresh deployment jobs per application, two fixed request intensities, two individually addressable replicas, randomized target and order. Counterbalance intensity order across applications. Hold request counts, routing, severity relative to the application SLO, and deployment specifications fixed within a comparison. Use a common Linux environment to limit confounding. No OS transfer claim. Eight jobs cannot establish eight physically independent hosts.

|Preassigned condition per job|Cases|Purpose|
|---|---:|---|
|Healthy typical, slow within limits, missing optional telemetry, unrelated slow peer|4|Positive health and false alarms|
|Local queue and execution delays, each with and without a concurrent slow off-path peer|4|Reject spurious upstream explanations|
|On-path dependency delay at two severities on each replica|4|Substitution and localization|
|Serial local and dependency delay, and overlapping competing delays|2|Exact multiple causes and justified uncertainty|
|Unfamiliar wrong result, and delayed response with indeterminate mechanism|2|Open-set safety|
|Total|16|128 physical case windows across eight jobs|

Capture four paired, time-ordered views of every window. V0 exposes all permitted sources. V1 suppresses ordinary local and outbound application timers and all their derivatives across both replicas for every case. V2 additionally withholds a required alternative witness. V3 combines the V1 mask with a preassigned conflicting, duplicated, stale or mis-scoped report, balanced within job. Apply equivalent masks to controls so missingness cannot identify the target. Leave independent request bindings available. V2 removes the separate mechanism witness for both candidate paths. V3 changes only the telemetry presentation. Archive transformations and lineage separately. These 512 views remain 128 cases, with four application clusters. Report contradictory V3 cases separately from stale or duplicate cases.

**Budget ceiling.** One acquisition cycle, eight jobs, two concurrent, ten minutes per job, 80 runner-minutes total. Per replica allow at most 12 baseline and 12 incident operations, two functional challenges and two read-only peer checks. Six bounded group reads and 64 KiB per decision, one targeted follow-up included within those six. Apply identical deadlines and payload limits to all arms. Two deterministic analysis passes, one CPU worker, 120 CPU seconds per pass. No GPU, fitting, adaptive threshold search, new infrastructure privileges or additional cohorts. Cap independent review at 20 reviewer-hours total. Escalate infeasibility to the owner before launch. Never shrink safety requirements to fit the budget.

## Independent adjudication and leakage barriers

* Before validation, nominate two reviewers independent of policy authorship, plus a tie-breaker. Require owner confirmation of availability. No replacement by the policy's own evidence checklist. Without this separation, stop at feasibility review.
* A separate evaluator seals nominal interventions, realized execution boundaries, independent witness records and negative controls. Confirm actual impact and route using evaluator-only instrumentation. Record failed injections, ambient breaches and disagreement with assignment. Never infer ground truth solely from the injection schedule.
* Reviewers independently annotate sufficiency for each distinct evidence bundle across methods and views, blinded to arm, scores, predictions and injected cause. Use a fixed worksheet for state, supported mechanism set, independence, scope, temporal order and contradictions. Deduplicate identical bundles only. Report raw agreement, Cohen's kappa where defined, disagreements and third-review resolutions. Unresolved support receives no credit. Estimate workload on development bundles before commitment.
* Separate truth adjudication from evidence sufficiency. Seal both before joining predictions. A correct guess lacking adequate evidence earns raw accuracy only. Report supported accuracy against evidence actually requested. Unknown ground truth or failed acquisition stays in the ledger and cannot generate a credited hit. If truth or review is incomplete, withhold the primary claim.
* Freeze source, manifest, hashes, SLOs, severity, clock tolerances, seeds, masks, reviewer rubric, eligibility and scorer before collection. Archive sanitized observations and their hashes before scoring. Pass only cutoff-safe, scoped evidence through a read-only interface. No labels, scenario IDs, intervention data, future probes or hidden clock offsets. Retire all validation lineages after a single look.

## Comparators and predefined decision rule

Primary comparator is **adaptive enhanced direct** with the same eligible original and alternative observations, targeted routing opportunities and resource ceilings. Allow it to use independent timing and challenge results directly. Freeze its strongest reproducible precedence rules before validation. Include strict original-source BEDI, fixed all-source direct, a graph-independent interval rule and the proposed substitution policy. Use common-source replay to separate information gains from reasoning gains. Ablate substitution, dependency binding, independence checks, contradiction handling and adaptive routing offline under the same ceilings. Unsafe ablations never authorize action. No learned comparator requiring training.

V1 is primary. V0, V2 and V3 are controls. One joint hit means correct positive health or exact replica and complete mechanism set. All 128 cases remain in each view's denominator, including open-set cases, unknowns, timeouts and unresolved faults. Fault state alone earns no joint hit. A submission is a healthy conclusion or a precise mechanism set. Report separately raw rankings, gated answers, supported hits, state coverage and mechanism coverage.

|Objective|Required result, specified before any evaluation|
|---|---|
|Accuracy|V1 supported joint accuracy at least 5 percentage points above adaptive direct overall, positive in every application, and at least 10 points above strict BEDI on the 64 single-stage delay cases. V0 loss at most 3 points relative to adaptive direct.|
|Coverage|V1 at least 80% independently supported submissions overall and 75% per application, with at least 75% of nominal healthy controls positively established. No credit for unsupported submissions. No coverage floor for deliberately insufficient V2.|
|Safety|V1 zero false healthy among 96 nominal faulty cases, at most one false alarm among 32 nominal healthy cases, and at most 5% incorrect or unsupported submissions. Neither state error count may exceed adaptive direct. Across all views, zero false peer attributions on off-path controls, zero accepted mechanisms lacking required witnesses in V2 and zero contested causes accepted with unresolved valid contradictions in V3.|
|Efficiency|Stay within every hard cap. V1 mean reads and bytes no greater than adaptive direct, p95 end-to-end replay latency no more than 110% of adaptive direct, and at least 10% fewer reads than fixed all-source direct. Record real probe overhead separately.|
|Reproducibility|Identical non-timing results, traces and denominators on the verification pass. No missing reviewer decisions or unreported collector failures.|

Use one intersection decision across gates. If targets prove infeasible at preflight, return for review. Do not lower them after inspection. Report all cases and condition-specific counts, full confusion matrices, false alarm and false healthy denominators, matched risk at 50%, 75% and 80% with fractional ties and unavailable points marked, per-tool latency and redundant reads. Predefine an ordinal evidence ordering before lock. No calibration claims.

Use paired per-application differences, equal weight per application, with jobs, cases and telemetry views nested. Report each difference, range, leave-one-application-out sensitivity and exact two-sided sign test with ties removed. No independent case-level inference. With four independent applications the smallest possible two-sided sign p-value is 0.125. Power at 5% is zero even under unanimous improvement. At a hypothetical 80% probability of improvement per application the chance of four favorable signs is 40.96%. No distribution-free finite two-sided 95% median interval is available at this size without assumptions. Report this explicitly. The study can screen feasibility only. Even passing all numerical gates cannot establish population superiority, equivalence or freeze readiness. Treat all ablations as exploratory.

## Roadmap pending explicit approval

1. **Feasibility review.** Confirm independent codebases, SLOs, permitted observation sources, reviewer capacity and budget. Stop if these cannot be secured.
2. **Development and lock.** On a distinct toy fixture verify denial handling, malformed records, clock skew, duplicate invariance, masking, budget exhaustion and label isolation. Publish the locked protocol and source on the research branch only after approval.
3. **Acquisition and review.** Hash and seal observations, realize the masks, run blinded adjudication, then unlock scoring. No retries selected by outcome.
4. **Comparison and audit.** Execute the one bounded cycle and deterministic replay. Independently reconstruct matrices and accounting. Publish failures, provenance, evidence disputes, costs and limitations.
5. **Stop.** Preserve historical commits, update research records and draft PR, verify remote SHA and all applicable P00-P06 checks including authorization denials, regression replay, hosted Kubernetes integration, lock and dependency audits. Return to the owner regardless of outcome.

No execution is scheduled. No confirmation, promotion, merge, frontend or remediation changes are proposed. The only decision requested now is whether the owner wishes to authorize a future feasibility review.
