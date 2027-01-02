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

## P07-A literature register | 2026-12-27

Reported findings only. No paper score below is a matched RESURGE comparison. Compute entries identify required resources. Exact hardware and reproduction costs remain unverified. [Development findings and hypotheses](implementation/phases/P07-A.md) are separate.

|Source and formulation|Published scope or result|Replication needs, limitation and proposed comparison|
|---|---|---|
|[Cloud-OpsBench v3](https://arxiv.org/abs/2603.00468v3) · [snapshot tools](https://github.com/LLM4Ops/Cloud-OpsBench)|754 cases, 11 models, maximum JRA .78 Boutique and .68 TrainTicket. Correct answers can lack closure.|Pin caches, evaluator, agent and inference budgets. Test simultaneous gains in JRA and closure. Repository parity with v3 unproven.|
|[ReAct](https://arxiv.org/abs/2210.03629)|Interleaved reasoning and actions. ALFWorld and WebShop gains of 34 and 10 points over prior RL or imitation approaches do not measure RCA.|Replay upstream prompt and tool history with local inference. Compare duplicate calls and completion at equal budgets.|
|[AIOpsLab](https://microsoft.github.io/AIOpsLab/) · [code](https://github.com/microsoft/AIOpsLab)|Orchestrates workloads, faults and agent interactions. No common JRA extracted.|Needs deployed services, telemetry and controlled resets. Repeat seeded faults to quantify run variance.|
|[RCAEval](https://arxiv.org/abs/2412.17015) · [code](https://github.com/phamquiluan/RCAEval)|735 incidents, three systems, 15 baselines. Coarse and fine localization differ.|Pin data version, metric windows and preprocessing. Compare ranking on common entities before assessing transfer to mechanism prediction.|
|[SREGym](https://arxiv.org/abs/2605.07161) · [code](https://github.com/SREGym/SREGym)|Live injected failures, up to 40% variation in end-to-end results across failure kinds.|Needs cluster, workload and model runtime. Stratify overlapping failures and control reset drift.|
|[R2Act](https://arxiv.org/abs/2607.04623)|302 incidents. Retrieval-assisted service accuracy 91.4–99.7%, recovery validity 36.8–60.3%.|Reproduce index, model and recovery evaluator. Check whether supported localization transfers to verified recovery separately.|
|[ORCA-bench](https://arxiv.org/abs/2607.28545)|Five frontier agents, best medium and hard RCA 25.3% and 10%.|Requires task environment, matched report detail, detection lag and model access. Vary one distractor per pair.|
|[Graph Traversal Agent](https://arxiv.org/abs/2606.08590)|Typed traversal plus validation. Entity F1 .6087 to .9130 on 23 shared ITBench scenarios with a fixed judge.|Pin snapshots, model and judge. Injection objects expose shortcuts. Remove injector metadata and perturb edge direction.|
|[PCMCI+](https://proceedings.mlr.press/v124/runge20a.html)|Conditional independence tests for contemporary and lagged links in autocorrelated series. No snapshot JRA.|Needs aligned histories and repeated statistical tests. Compare simple onset order first. A single snapshot cannot identify causal lags.|
|[Decision-theoretic troubleshooting](https://www.microsoft.com/en-us/research/wp-content/uploads/1999/01/Decision-Theoretic-Troubleshooting.pdf) and [adaptive submodularity](https://arxiv.org/abs/1003.3967)|Probabilistic test selection and conditional greedy guarantees under structural assumptions. No transferable incident score.|Estimate outcome tables and costs, enumerate candidate outcomes on CPU. Correlated reads can violate assumptions. Compare entropy reduction with direct expected error reduction.|
|[Calibration](https://arxiv.org/abs/1706.04599) and [selective classification](https://arxiv.org/abs/1705.08500)|Temperature scaling and risk-controlled rejection. Nearly 60% coverage at 2% top-five ImageNet error in the latter work.|Need disjoint labeled calibration groups and model scores. Temperature scaling cannot fix a missing hypothesis. Measure transfer and risk at common coverage.|

Outstanding before freeze are repository-level reproduction checks, compute measurements, evaluation parity and independent calibration. No novelty inference from this register.

## Learning review | 2026-12-29

[Lu et al., Beyond Fault Localization, v2](https://arxiv.org/abs/2608.21310) examines the evidence and propagation route behind an agent's answer. For LEARN-01, a correct service-mechanism pair cannot establish evidence closure. Future tool experiments must retain acquisition trajectories. [RCAEval RE1](https://zenodo.org/records/14590730) provides a separate cross-application test of metric ranking. Its public cases cannot establish prospective reliability.
