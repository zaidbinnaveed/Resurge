# ADR 3 | Evaluation draft

Use blueprint section 7 route B. Prespecify 20–30 development cases across workloads and difficulties. Group by fault family and configuration before selecting disjoint held-out IDs. Publish selection and manifest hashes before testing. Limit conclusions to that subset.

Compare upstream ReAct to BEDI at temperature zero with 20 interaction steps and identical local weights, context, observations, tools, seeds, token caps and timeout. Freeze prompts, tokenizer, runtime, cost weights, evaluator and data hashes in P02 before relevant runs. Verify scorer parity on controlled examples. Isolate labels and golden paths in a separate evaluator. Audit metadata leakage.

Measure paired JRA and ECR differences with group bootstrap 95% intervals. Include every timeout, abstention and malformed run. Report joint success, component and fault accuracy, milestone coverage, ordering, efficiency, calibration, coverage, redundant calls, planning tokens, latency and memory. Correct multiple secondary comparisons. Ablate rules, graph, retrieval, cost ranking and evidence gates. Preserve immutable JSONL locally with provenance and publish only permitted summaries.

For the independent lab track use section 7 fixtures, seeded loads and deterministic runbooks. Freeze healthy thresholds and deadlines before trials. Repeat at least three times per feasible scenario. Require sustained error and p95 bounds, revision match and functional transactions. Count spontaneous recovery separately, censor timeouts explicitly and report false closures, unauthorized effects and rollback failures.

## Related work and source review | 2026-12-26

Opened all 33 section 17 links. R1 v3 identifies the November 6 revision. R2 HEAD observed at a38ef39616e1d1dfaa497948eb140ce5d58223cc. Alignment, redistribution rights and scorer parity remain unverified. S2 lists Apache 2.0. Review notices and artifact digests before use.

| Blueprint sources | Design consequence |
|---|---|
| R1–R2 Cloud-OpsBench | Preserve official evidence scoring alongside diagnosis |
| R3 R2Act, R7 Incident-Arena | Measure functional recovery separately |
| R4 ORCA, R5 SREGym, R8 SRE-Marathon | Stratify difficulty and defer overlapping live events |
| R6 graph-guided RCA | Check shortcuts and measure incremental value over graph alone |
| R9 SWEOps | Exclude autonomous software repair |
| R10 AIOpsLab, R11 RCAEval | Consider independent transfer tests after core validation |

Before algorithm freeze extend review to active diagnosis, information gain, budgeted tool selection and evidence verification. No measured results or novelty claim.
