# P07 decision | 2027-01-02

**INELIGIBLE under the specified independence and power requirements. Close the Cloud-OpsBench confirmation route.** Approval A covered assessment. B was conditional. C remains withheld. No reserved case was accessed, no independent certification was issued and no confirmation attempt was consumed. This is a feasibility decision, with no finding about the true performance difference.

This decision supersedes the five-point proposal and open questions in the [readiness report](p07-confirmation.md). Preserve the [original reference](p07-reference.md), [proposed source pins](p07-proposed-pins.json) and [experimental record](consolidation.md). Unfilled execution fields remain intentionally unfilled. No authorization to run follows from this document.

## Why external clearance cannot resolve the power shortfall

The [pinned public release summary](https://raw.githubusercontent.com/LLM4Ops/Cloud-OpsBench/a38ef39616e1d1dfaa497948eb140ce5d58223cc/README.md) reports 754 cases, 57 fault types, 550 Online Boutique cases and 204 Train-Ticket cases. Subtracting the 24 exposed cases leaves **at most 730** before all other exclusions. This is arithmetic on public totals, not an inventory of eligible cases.

Under the [family and configuration split](../docs/benchmark-protocol.md), keep each fault type intact as the narrowest allowed family. Merge connected templates, deployments, normalized duplicates and workload variants transitively. Remove whole components touching any exposure or unresolved provenance. Even granting separate type groups within each system gives at most 2 × 57 = **114 groups**. Sharing families across systems gives at most 57. No assumption that these upper bounds are attained is needed.

### Necessary sample size before screening

Keep the readiness requirement of at least 80% detection power and no more than 5% false positive probability in every prespecified scenario. Consider just one required scenario, 30% discordance and perfect within-group dependence. Every independent group supplies one paired JRA difference, win (+1), loss (−1) or tie (0). Within-group repeats add no information here. Use the same group outcome distribution regardless of size, so the expected case-weighted difference is also the specified effect.

|Mean effect|Win, loss, tie probabilities|Maximum power at 57 groups|At 114 groups|Minimum groups for 80%|
|---|---|---:|---:|---:|
|0|0.15, 0.15, 0.70|—|—|—|
|+0.10|0.20, 0.10, 0.70|39.79%|62.90%|180|
|+0.05|0.175, 0.125, 0.70|16.89%|25.11%|737|

The [offline calculation](p07_verify.py) enumerates multinomial outcomes by discordant count and wins. For G groups, n discordances and w wins, null mass is Binomial(G, 0.30) at n times Binomial(n, 0.5) at w. Sort by descending likelihood ratio (1 + effect/0.30)^w × (1 − effect/0.30)^(n−w). Spend 0.05 null mass from the top with fractional inclusion at the boundary. Sum selected alternative mass. This is the Neyman–Pearson upper bound for a randomized one-sided test of these simple hypotheses on the paired differences. The test even knows the alternative. The proposed interval and practical criteria cannot beat that bound while controlling size. Numerical enumeration uses floating point, without simulated cases. At ten points the bound rises from 79.8721% at 179 to 80.0694% at 180.

These minima are necessary, never sufficient. Even the generous 114-group ceiling fails at ten points. At five points even 730 independent singleton cases would fall short. The earlier approximate 933-group illustration used a two-sided normal approximation. The calculation above intentionally gives the test more favorable conditions. This conclusion depends on the agreed stress scenario and family policy. It does not assert actual perfect correlation, actual contamination or universal benchmark inadequacy. Do not weaken those safeguards after checking feasibility.

## Final protocol of record, closed before execution

1. **Target.** Restore the [historical ten-point objective](../docs/implementation/phases/P07-A.md) against the strongest matched alternative. Five points corresponds to one extra correct diagnosis per 20 cases. No operational valuation supports halving the objective, and the exposed gain of 1/24 cannot justify a lower bar. Five points remains sensitivity analysis only. The blueprint's separate 15-point same-model ReAct stretch goal is unevaluated.
2. **Frozen contrast.** At source 0ff12478399ad7474d2790de2d61c5fdc7cc0858 compare CLOUD-01-12 hybrid against CLOUD-01-11 relative, the strongest distinct deterministic development comparator. CLOUD-01-13 gate-hybrid is descriptive. No learned weights, new thresholds, model comparison or algorithm changes. Any inference would concern only eligible snapshots of Online Boutique and Train-Ticket under the pinned tools. A pooled result would establish neither separate system wins nor deployment generality.
3. **Eligibility.** Require both systems, complete access and rights evidence, blinded manifest commitment, at least 180 independent groups and 180 cases, effective group count N squared divided by sum of squared sizes at least 15, and the full power screen. Retain the [readiness scenarios](p07-confirmation.md) with +0.10 replacing +0.05 for primary detection against zero. A failed necessary bound ends screening before data access. No substitute, subgroup rescue or retry.
4. **Execution specification.** Incorporate the readiness report's runtime, boundary, scoring and failure table unchanged. Namespace only, identical cache, 19 unique reads plus submission, rank one, official normalized component and cause conjunction. Keep abstentions, malformed answers, budget failures and policy timeouts in N with zero diagnostic credit. Preserve completed evidence for official ECR. Halt on infrastructure, input, isolation or scorer integrity failures. No silent deletion. Use a single sealed attempt and no result-driven changes.
5. **Decision.** Average paired differences over all cases. Resample whole groups together 10,000 times with CPython Random(701), case-weight each draw and use linear 2.5th and 97.5th percentiles. Require a nondegenerate interval with lower bound above zero and observed gain at least 0.10. This would demonstrate a positive difference with an observed ten-point gain, not a guaranteed ten-point population benefit. Power concerns detection against zero only. Report all secondary diagnostics descriptively, including historical 70% observable coverage, evidence closure, unsupported submissions and costs. No selective accuracy or secondary contrast can replace the primary outcome.

## Reproduction completed on exposed data only

From the repository root on the pinned Windows CPython 3.12.16 environment with existing development assets, run `.venv\Scripts\python.exe -I research/p07_verify.py`. The verifier reads the original Git blobs into a temporary workspace, verifies 15 pinned files, checks harness, scorer and all 24 cache and annotation digests, then uses the original development runner and isolated scorer. It takes no case selection argument and downloads nothing. Eight scorer controls passed. Across 72 development arm-case traces, all 18 aggregate checks matched [the archive](p07a-development.csv).

|Arm|Component|Fault|Joint|Closure|Submitted|Reads|
|---|---:|---:|---:|---:|---:|---:|
|Hybrid|23|23|22|18|24|267|
|Relative|22|23|21|17|24|268|
|Gate-hybrid|17|17|17|15|17|260|

This verifies archived aggregate reproduction. It supplies no independent estimate, held-out adapter validation or clean-machine certification. The development difference was +4.17 points, below both proposed thresholds. Retain negative results and failed gates.

## External evidence and handoff

No outside action is needed to establish the upper-bound failure. The following evidence was unavailable and would independently be required for certification. Do not request reserved access to collect it now.

|Responsible party|Evidence required|
|---|---|
|Owner and disinterested custodian outside development, tuning and scoring decisions|Signed appointment, conflict declaration, isolated read-only storage and auditable chain of custody. Return only signed aggregate counts and salted commitments.|
|Developers, workstation administrators, GitHub Actions administrators and relevant storage or inference providers|Dated attestations and retained access, download, job, cache and model-input logs spanning development. Reconcile index visibility separately from observations, labels and performance feedback. Unbounded gaps prevent certification.|
|LLM4Ops maintainers and applicable third-party rights holders|Written scope of the [MIT license](https://raw.githubusercontent.com/LLM4Ops/Cloud-OpsBench/a38ef39616e1d1dfaa497948eb140ce5d58223cc/LICENSE) for cached data, annotations and third-party records, permitted processing and publication terms.|
|Independent custodian and statistical reviewer|Signed lineage rules, exposure exclusions, reconciliation counts, group sizes, manifest commitments and pre-outcome power verification. No case identities to developers.|

**Owner accepted closure on 2027-01-02.** P07 is a documented feasibility failure under [ADR 0008](../docs/adr/0008-release-scope.md). Keep C withheld and PR 7 in draft. The owner authorized P08 cumulative backend, security, resilience, performance and reproduction validation. Then use existing CLI/API demonstrations and complete release documentation, limitations and clean-install verification. No additional research, replacement cohort, model training or frontend is needed. No P08 work or publication was initiated here.
