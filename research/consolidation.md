# P07-A | Consolidated research report

**2026-12-30. Development evidence only.** RESURGE investigated whether bounded evidence gathering could identify both the responsible component and the fault mechanism, with enough supporting evidence to distinguish diagnosis from a guess. The strongest observed Cloud-OpsBench development formulation was deterministic. **Machine learning superiority was not demonstrated.** The experiments did not establish independent benchmark performance or authorize recovery.

## From observations to diagnosis

The [original BEDI design](../docs/adr/0006-bedi.md) combined typed evidence, graph and cost-aware investigation, candidate ranking and abstention. In the [two-case replay](../docs/implementation/diagnostics/P05-summary.md), every arm missed both joint diagnoses. V1 accepted repeated symptoms. V2 required mechanism evidence and withheld both answers. In [simulation](../docs/implementation/diagnostics/P07-A-search.md), graph gains depended on edge direction. Lower read counts did not justify accepting a single unconfirmed signal.

The later Cloud-OpsBench policy used the evaluator's object and cause vocabulary, inspected local mechanisms and route configuration, and used relative latency to rank unresolved targets. Direct findings precede fallback candidates. The latency ratio compares current latency with normal latency floored at 1 ms. It can rank a downstream symptom above its cause. No model reranker or graph traversal is part of the selected combined arm.

## Cloud-OpsBench development replay

All counts below use the **same 24 exposed development cases** across Boutique and TrainTicket, including the two smoke cases. These snapshots informed design. Joint root cause accuracy (JRA) requires the correct component and mechanism together. Evidence closure rate (ECR) uses official milestones. Every case remains in both denominators. Wrong counts include only incorrect submissions.

|Arm|Joint|Component|Mechanism|Closure|Answered|Wrong|Scored steps|
|---|---:|---:|---:|---:|---:|---:|---:|
|Typed screen|7|18|11|1|23|16|167|
|Adaptive fixed|18|19|22|15|24|6|267|
|Forward graph|19|20|22|15|24|5|280|
|Routing only|19|20|22|16|24|5|267|
|Relative latency without routing|21|22|23|17|24|3|268|
|**Combined reference**|**22**|23|23|18|24|2|267|
|Combined with evidence gate|17|17|17|15|17|0|260|
|Combined plus Qwen reranking|22|23|23|18|24|2|267|
|Upstream ReAct on local Qwen|0|2|0|0|22|22|94|

**22/24 (91.67%) is a development JRA.** The combined arm scored 15/16 on Boutique and 7/8 on TrainTicket. ECR was 75%. Its one-hit gain over the strongest deterministic alternative was 4.17 percentage points. The exploratory paired interval was 0 to 12.50 points across eight category groups and ignored model selection. No superiority follows.

The original gate requires one finding with at least two distinct evidence facets. It withheld seven answers, including five correct ones. Coverage and all-case JRA were both 70.83%. Conditional accuracy was 17/17, yet two submissions lacked official closure. Facets may be correlated. The gate is neither a calibrated probability nor an authorization check.

The combined arm used 0.04532 s summed warm decision time versus 12.57149 s with Qwen reranking, with unchanged joint accuracy. ReAct used 3,363.90 s with substantial prompt reuse, 34 invalid steps and two exhausted budgets. Timing excludes setup and scoring. The cache-only environment lacked separate source trees. These observations apply to this local configuration only. Use the corrected category-aware ECR and multiline graph results. Earlier invalid analyses remain in the [register](README.md).

Sources: [arm identities](cloud-01.csv), [measured counters](p07a-development.csv), [replay diagnostics and uncertainty](../docs/implementation/diagnostics/P07-A-cloud.md).

## What transferred and what failed

Each row describes its own study. Do not pool denominators, mechanisms or observation schemas.

|Study|Finding and limitation|
|---|---|
|[REP-01](replica-01/results.md)|Replica ordering recovered 2/4 versus 0/4 in natural order, using 37 versus 33 reads. Two calibration deployments cannot validate confidence.|
|[REP-02](replica-02/results.md)|Partial readiness recovered two supported answers. Direct matched 2/6 joint hits with 46 fewer reads.|
|[REP-03](replica-03/results.md)|Configuration checks preserved 2/6 with 18 versus 58 reads, but increased replay time. Global matching mixed startup and readiness events.|
|[REP-04](replica-04/results.md)|Same-event TLS reasoning got 4/6 versus 2/6 and withheld two. A single fault family explained both gains.|
|[LEARN-01](learn-01/results.md)|Metric fusion transferred poorly to Sock Shop, 25/125 versus 30/125 for anomaly ranking.|
|[LEARN-02](learn-02/results.md)|Two-stage logistic ranking reached 46/125 versus 31/125 on Train Ticket. The lower bound was negative and calibration unreliable.|
|[LEARN-03](learn-03/results.md)|Enriched observations raised logistic hits from 12 to 16 of 24 in a shifted fixture. Exploratory boosting reached 22. Constant confidence failed.|
|[LEARN-04](learn-04/results.md)|Boosting with refusal verification got 26/30 versus direct 29/30. Adaptive acquisition tied random at 20/30 with higher latency.|
|[LEARN-05](learn-05/results.md)|Selective prediction got 94/144 versus direct 95/144 and 62/108 versus 64/108 on difficult cases. Platform effects reversed. Only four submissions cleared .8.|
|[LEARN-06](learn-06/results.md)|Matched Windows and Linux workloads yielded deadlines versus explicit refusals on the same intervention. Corroboration got 106/144 versus targeted learning 98/144. Zero false healthy came with 21/24 false alarms. No arm submitted at .8.|
|[EVID-01](evid-01/results.md)|Across two applications and six hosted jobs, BEDI got 95/132 versus adaptive direct 101/132 at 703 reads each. No false healthy or false alarms, but 13 unknown and 24 unresolved faults. Submission coverage 71.97% missed 75%. All six comparative losses involved missing application timing.|

Independent transaction checks mattered within EVID-01. Removing them introduced 12 false healthy decisions. Removing contradiction handling produced six false alarms. These are fixture-specific ablations. The shared harness, limited applications and incomplete telemetry constrain generalization. The endpoint and functional probes do not exist in the original Cloud-OpsBench interface. No later evidence, labels, models, replica transforms or scoring rules enter the reference.

[Anomaly detection](../docs/implementation/diagnostics/P04-summary.md) is a separate accepted engineering component. Its simulated detection metrics do not establish root-cause accuracy. Research predictions remain outside the recovery permission boundary.

## Final disposition

Retain CLOUD-01-12 for the sole proposed P07 comparison. Preserve CLOUD-01-13 for selective analysis and CLOUD-01-11 as the strongest eligible deterministic comparator. See the [candidate record and eligibility blockers](p07-reference.md). EVID-02 implementation and acquisition are cancelled under [ADR 0008](../docs/adr/0008-release-scope.md). No experimental result was rerun for this report.
