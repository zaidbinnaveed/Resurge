# Resurge

## Evidence-driven Kubernetes investigation and verified recovery

Technical project report · Version 0.1.0 · January 2027

Zaid Bin Naveed · DevOps and AIOps engineering project

### Abstract

A failed transaction can justify opening an incident without establishing its cause. A restored endpoint can also look healthy before the application completes a useful transaction. This project examines how an incident system can handle both gaps without giving a diagnostic model permission to modify a cluster.

Resurge combines a PostgreSQL incident coordinator, a bounded investigator and a separately authorized GitOps recovery exercise. We evaluated detection on generated telemetry, diagnosis on exposed snapshots, and recovery on a disposable Kubernetes cluster. These experiments answer different questions.

The detector identified 35 of 40 simulated fault episodes. The selected BEDI configuration achieved 91.67% joint accuracy on 24 exposed development cases, one more correct case than its strongest deterministic comparator. A pre-execution feasibility analysis ruled out the proposed independent comparison under the required grouping and power assumptions. The live investigator abstained in all four disruptions. The separately authorized broker restored service in three normal trials. A rejection control preserved escalation even after successful receipts.

The defensible contribution is an inspectable engineering workflow with explicit limits on evidence, authority and incident closure. Diagnostic superiority and production readiness remain unestablished.

### Reading guide

Sections 1–3 describe the problem, system and trust boundaries. Sections 4–7 explain detection, diagnosis, experiments and statistical feasibility. Sections 8–10 present the operational demonstration, security review and conclusions. Section 11 provides sources. The accompanying release includes a runnable transcript and a laboratory guide.

## 1. Problem and objectives

### The operational question

Consider a checkout request that crosses a gateway, a checkout service and a payment service. A 503 at the gateway could reflect a broken route, an unavailable dependency or a downstream timeout. Restarting the gateway would change state without resolving that ambiguity. Conversely, a repaired selector can produce ready endpoints even while a transaction still fails.

Resurge asks when an operator has enough evidence to advance an incident. A detection decision needs a reproducible signal. A diagnostic decision needs support for both a component and a mechanism. A recovery decision needs authority over a particular change and fresh evidence that the requested behavior returned.

### Questions and units of analysis

|Question|Observation unit|Success condition|
|---|---|---|
|Can the detector identify faults?|Window and fault episode|Persistent alert during the fault|
|Can BEDI explain a failure?|One cached incident|Correct top component and cause|
|Can a change be constrained?|One bound proposal|Only the permitted sync is issued|
|Can closure be trusted?|One verification trial|State and transaction checks agree|

### Constraints

One developer used a low-memory Windows host and ephemeral Linux runners. Local tasks stayed serial and CPU-based. Full orchestration ran on hosted infrastructure. The project uses a three-service application with synthetic transactions. It does not access real customers or process payments.

The scope decision [1] preserves negative evidence and permits a CLI/API demonstration. It excludes an optional frontend, additional training and a substitute confirmation corpus. No university grading weights or compulsory platform requirements have been assumed.

## 2. System architecture

### Figure 1. Data flow and authority

```text
Transaction probe --> Gateway --> Checkout --> Payment
                         |           |            |
                         +------ observations ----+
                                      |
                               signal detector
                                      |
Operator CLI --> FastAPI v1 ----> PostgreSQL <--> leased worker
                                      |
                            evidence and audit history
                                      |
                            diagnosis or escalation

Lab approval --> broker journal --> scoped Argo CD sync
                                           |
                                    Payment service
                                           |
                         state + fresh transaction receipts
                                           |
                              verifier --> close or escalate
```

The two paths have different entry points. A diagnostic outcome does not issue a grant. The lab operator introduces a known disruption separately, and the broker can reconcile only a preauthorized target. The investigator cannot learn the answer from a repair grant [2, 3].

### Engineering choices

Python 3.12 and FastAPI expose a versioned contract. SQLAlchemy and psycopg connect to PostgreSQL 17. Alembic tracks schema revisions. Keeping incident state, work reservations and audit records together lets a transaction commit related changes atomically. This reduces queue infrastructure but makes database availability a shared dependency.

Docker Compose isolates the database. A one-node kind cluster hosts the synthetic services. Calico restricts connectivity. Prometheus scrapes metrics and OpenTelemetry provides trace context. Argo CD reconciles desired state from Git. A separate SQLite journal serializes broker operations within the disposable run. It is not the incident database.

The versioned OpenAPI snapshot and independently specified state transitions give reviewers stable interfaces for regression testing. Dependency versions are locked with uv. The lab builds use digest-pinned bases and signed distribution updates, so final image IDs and software inventories are captured per build [4].

## 3. Incident lifecycle and control boundaries

### Figure 2. One disruption, two independent decisions

```text
Gateway returns 503 on three consecutive probes
  |
  +--> Two persistent alerts --> One incident key
  |                               |
  |                     Gateway evidence only
  |                               |
  |                     Insufficient mechanism
  |                               |
  |                         ESCALATED
  |
  +--> Operator observes known selector drift
             |
        Bound approval --> reserve and revalidate
             |                   |
             |             stale or invalid --> DENY
             v
        Scoped sync --> fresh state and receipt checks
                              |                  |
                      policy accepts       policy rejects
                              |                  |
                          RECOVERED          ESCALATED
```

### Reliable delivery

The API binds a request key to its content and scope. An identical retry reuses the reservation. Conflicting reuse returns HTTP 409. A worker claims a queued or expired job with a time-limited lease and a generation number. A later owner increments that generation. A stale completion must fail the ownership checks even if the old process resumes. This guards database commitments without assuming that a remote side effect can always be repeated safely.

### Authority and failure

An operator can write within scope. An auditor can read but cannot request cancellation. The lab observer uses a restricted Kubernetes identity. A short-lived grant binds the intended revision, target identity, evidence and verification policy. The broker journals its reservation, checks freshness and dispatches a confined sync. Unexpected write outcomes require reconciliation before another attempt.

The verifier checks identity, configuration, sync state, endpoint readiness and a new transaction trace. Five valid receipts must each take less than 500 ms. A rejection policy can still prevent closure. Separate processes and permissions reduce accidental authority transfer, but a compromised runner remains outside this protection [3].

## 4. Anomaly detection

### Inputs and scoring

For each observation use the failed-request fraction, p95 latency in milliseconds and fraction slower than 250 ms. The live probe adapter supplies a single transaction as a point. Its latency is a proxy for the window statistic used in simulation. Missing, invalid, stale or out-of-budget observations interrupt persistence.

For each feature j, compute the median absolute deviation of the healthy reference, with floors 0.01, 15 and 0.05 respectively. Divide each coordinate difference by its scale before computing Euclidean distance. Let d5(x) denote the fifth-smallest distance to a reference point. Divide d5(x) by the 99th percentile of healthy calibration distances, floored at 0.01. A reading at least one crosses the threshold. Two adjacent crossings are required [5].

The fixed comparator uses the maximum of error/0.20, latency/500 and slow-fraction/0.95. The service-level comparator uses the maximum of error/0.05 and latency/250. All three use the same persistence requirement. The fifth neighbor limits the influence of one unusually similar example but costs a search over the small stored reference.

### Evaluation design

The fixed generator uses seed 411 for 20 healthy reference runs and 10 calibration runs, yielding 400 and 200 windows. Seed 412 supplies 60 test runs of 20 half-minute windows each. Six scenarios share a workload setting in each block: healthy, noise, outage, configuration, pressure and latency. Four fault families each contribute ten episodes. Each active episode lasts ten windows.

Across 1,200 test windows there are 400 positive and 800 negative labels. A true-positive window is a persistent alert during an active fault. Episode detection requires an alert start during the episode. Count misses separately from time to detection so slow or missed incidents cannot disappear into a latency average. No window count is treated as a count of independent systems.

## 5. Detection results and diagnosis methodology

### Detection on the seeded fixture

|Method|TP|FP|FN|Precision|Recall|F1|Episodes|
|---|---:|---:|---:|---:|---:|---:|---:|
|Fixed|90|0|310|100%|22.50%|36.73%|10/40|
|Service level|200|0|200|100%|50.00%|66.67%|29/40|
|Fifth neighbor|297|1|103|99.66%|74.25%|85.10%|35/40|

Precision is TP/(TP+FP). Recall is TP/(TP+FN). F1 is their harmonic mean. The neighbor method detected all outage, configuration and latency episodes, but only half of the pressure episodes. Overlap with normal latency variation is a plausible explanation. The experiment does not isolate that explanation. One false positive window also matters when alarms create operator work. Separate severe recorded fixtures did not distinguish the methods [5].

### Budgeted evidence-driven investigation

BEDI separates evidence acquisition from commitment. The engineering reader represents a bounded dependency graph and associates facts with source and payload digests. One formulation weights a vertex by how many abnormal starting points reach it, reserves probability mass for an unknown cause and ranks affordable reads by expected uncertainty reduction per unit cost. Its assumed channel reliability of 0.85 is a design assumption, not a measured guarantee [2].

The engineering v2 gate requires distinct supporting payloads and a specific mechanism indicator. Contradictory or insufficient evidence leads to abstention. A gateway span and a probe can report the same symptom twice. They do not by themselves identify a failed selector.

The selected Cloud-OpsBench research variant is a separate deterministic implementation. It inspects bounded cached observations, evaluates mechanism and route mismatches and falls back to relative latency ranking. It uses neither a trained reranker nor the live broker. The graph-based reader and the selected offline ranking policy must not be conflated [6].

## 6. Diagnostic experiments

### Protocol and measures

The public Cloud-OpsBench snapshot [7] supplied 16 Online Boutique and eight TrainTicket development incidents. Two cases per system/category stratum were chosen by a deterministic hash ordering. The smoke cases are included in the 24. Parsers and ranking decisions changed after exposure. These cases therefore measure development behavior.

The selected deterministic policies have a limit of 19 distinct tool reads and a submission. Joint root cause accuracy (JRA) requires both top-ranked component and mechanism to match. Evidence closure rate (ECR) measures completion of official investigation milestones. These measures can disagree. Abstentions count in the all-case denominator. Conditional accuracy uses submissions only [6].

|Policy|Joint hits / 24|ECR hits / 24|Submitted|Steps|
|---|---:|---:|---:|---:|
|Adaptive fixed|18|15|24|267|
|Forward graph|19|15|24|280|
|Relative latency|21|17|24|268|
|Hybrid BEDI|22|18|24|267|
|Gated hybrid|17|15|17|260|
|Local ReAct|0|0|22|94|

### Interpretation

Hybrid BEDI achieved 22/24 (91.67%), including 15/16 Boutique and 7/8 TrainTicket. Relative latency achieved 21/24 (87.50%). The difference is one case, or 4.17 percentage points. The exploratory paired interval of 0 to 12.5 points ignored policy selection. It cannot support a superiority claim.

The gated variant answered 17/24 correctly and withheld seven answers, including five correct ones. Its 17/17 conditional accuracy conceals lost coverage. Two accepted answers lacked official closure. Adding local Qwen reranking to the combined arm did not improve joint hits. The ReAct outcome describes a constrained CPU configuration and does not establish the performance of other models or deployments.

The separate integrated Windows model smoke missed both joint diagnoses twice and achieved closure on one of two cases. Repeatable predictions can be consistently wrong. This check validates plumbing and provenance [8].

## 7. Why independent confirmation closed

### Eligibility and power

The public release describes 754 cases across 57 fault types and two systems. At most 730 remain after removing the 24 exposed cases. Distinct identifiers do not establish independence. Shared generators, configurations, faults and workload variants may link incidents. Original preparation enumerated directories across the pool. Historical non-access to all remaining payloads cannot be certified [9].

The intended comparison was the mean paired top-one difference between hybrid and relative. The practical target was ten percentage points, with a positive lower confidence bound. The proposed analysis would resample whole independent groups 10,000 times. No reserved outcomes were obtained.

The feasibility screen required at least 80% detection power and at most 5% false positives in every declared scenario. With 30% discordance and perfect within-group dependence, each group provides one difference. The null win/loss/tie probabilities are 0.15/0.15/0.70. A ten-point alternative gives 0.20/0.10/0.70. Ranking multinomial outcomes by likelihood ratio yields an optimistic power bound for a one-sided test.

Even allowing one group per fault type per system gives at most 114 groups. The bound at 114 is 62.90%. At least 180 groups are necessary, before checking any other constraints. Five points would require at least 737. The route was closed as INELIGIBLE under these assumptions. This does not assert that all real groups are perfectly correlated or that the policies are equivalent [9].

### Negative and transfer evidence

In the replica studies, one family explained both gains from same-event reasoning. Logistic ranking improved one transfer result to 46/125 versus 31/125, but the interval included possible loss. Another selective study produced 94/144 versus 95/144. In EVID-01 across two applications, BEDI achieved 95/132 compared with 101/132 for adaptive direct at 703 reads each. Coverage of 71.97% missed the 75% target. All six comparative losses involved missing application timing [6, 10].

These studies use different applications and denominators. Pooling them would hide transfer failures. The project retained these results and ended further training and acquisition.

## 8. Live engineering demonstration

### Procedure

The P09 exercise ran on a clean hosted Linux checkout with disposable PostgreSQL and one kind node. The CLI replay creates and processes a synthetic incident. The Kubernetes exercise separately checks live telemetry. The lab operator changes the payment selector so the service has no matching endpoints. Five healthy samples precede three failed requests and five restored samples per trial [11].

Two alerts reuse the same incident key. In all four disruptions, the read-only investigator returned missing_mechanism. The operator's known selector change is excluded from the diagnostic inputs. A distinct grant authorizes reconciliation to a specific Git revision. The verifier requires fresh receipts even after the desired selector returns.

|Trial|Observation|Total time|Policy|Outcome|
|---|---:|---:|---|---|
|1|7.799 s|17.199 s|Receipt|Recovered|
|2|7.846 s|17.246 s|Receipt|Recovered|
|3|7.838 s|17.152 s|Receipt|Recovered|
|4|7.862 s|17.199 s|Reject control|Escalated|

### Findings

The rejection trial had functional success. Its policy deliberately rejected closure. This demonstrates a decision boundary rather than a failed physical restoration. The three successful normal trials demonstrate the separately authorized workflow. They provide no estimate of autonomous repair success.

The P09 job passed 125 tests in 14.74 seconds. CLI elapsed time was 1,536.7 ms. For 100 serial authorized loopback reads, median latency was 2.322 ms and p95 was 2.717 ms. The server used 0.170 CPU seconds over the read sample and its maximum sampled resident set was 84,819,968 bytes. Observation and total timings share a start point and include probe scheduling. These are run-specific measurements without concurrent load or production traffic.

The exercise also denied anonymous reads, auditor cancellation, cross-namespace observation and ConfigMap creation. Admission rejected each substituted revision. Revocation and emergency stop prevented redispatch [11].

## 9. Security, resilience and reproduction

### Threat review

Untrusted telemetry may include misleading text. The reader has bounded inputs, scope checks and evidence identifiers. The offline model receives filtered inputs without a shell or broker credential. Scoring runs separately from inference. This is a trusted workstation arrangement. Separate processes do not provide strong isolation against malicious local code.

A wrong revision, changed target, duplicated approval or uncertain dispatch could create an unintended effect. The broker checks proposal identity and journal state. There is still a race between reading one Kubernetes object and writing another. A compromised administrator or runner remains a trust dependency. No production access is authorized.

### Supply chain

The first Debian inventories reported eleven critical package matches. The first Alpine attempt still reported a critical match in each runtime. Updating distribution packages and removing unnecessary runtime pip brought the observed critical count to zero. The two inventories retained eleven high matches across BusyBox, OpenSSL and SQLite [8]. A match counts a package and advisory, not a distinct exploit.

The owner accepted only these matches for the restricted educational lab. No BusyBox CGI service, permissive certificate callback or untrusted SQLite workload is intended. Keep PostgreSQL on loopback, restrict pod traffic, use ephemeral identities and discard the lab. Host and infrastructure images were outside these two inventories. Updates and vulnerability feeds can change future results.

### Reproduction strategy

A release checkout contains the CLI transcript, pinned development manifests, dependency lock and workflow. Python 3.12 can display the offline record with python -I scripts/demo.py. The hosted suite migrates a fresh database, reverses and reapplies the schema, tests the runtime role, exercises the lab and compares five restored tables. A separate test closes an idle database connection and checks recovery. Injected unavailability should yield a sanitized 503 while liveness remains accessible.

The operator guide [12] distinguishes fresh hosted execution from playback and optional CPU replay. Archived detection scores, diagnosis counts and trial times have separate provenance. No secret, private trace, model weight or reserved case is needed to read this report.

## 10. Discussion and conclusions

### Internal validity

The comparison across shared development cases controls the case mix but does not remove selection bias. Calibration data and a repeated observation of a single mechanism cannot establish transfer. Treating every window as an independent incident would also overstate the amount of evidence. The feasibility calculation makes the assumed dependence explicit.

The lab has a common operator, runner and observation stack. The verifier uses new receipts and separately checks state, but it shares a host with other components. The negative control tests a refusal policy. It does not reproduce every way a repair could fail, and five successful receipts cannot establish sustained availability.

### Practical implications

The pressure misses show why detection should be reviewed by failure family. The gated ranking shows why every displayed accuracy needs a denominator. The fourth recovery trial shows why an operator needs separate indicators for application functionality and incident closure. These distinctions matter even when a workflow has very low local latency.

The engineering contribution is a reproducible chain of scoped observations, recorded decisions, constrained changes and verification. A useful operator can decline to diagnose when causal evidence is weak while a separately approved, known correction proceeds through its own checks.

### Conclusions

BEDI achieved 91.67% joint accuracy on 24 exposed development cases. Independent diagnostic superiority remains unestablished. Cloud-OpsBench confirmation closed as INELIGIBLE under the recorded independence and power requirements.

Autonomous root cause identification remains unverified. Controlled recovery validates the separately authorized remediation workflow. Production readiness has not been established.

A future maintainer should refresh expiring software inventories, reassess dependencies and repeat restore drills when the environment changes. Those maintenance activities do not justify tuning the frozen diagnostic policy. Any new scientific study requires a separate decision.

## 11. References and evidence index

The numbered references identify implementation decisions, experimental records and the upstream release. Repository links resolve relative to the report in the versioned source tree.

[1] [Owner-approved release scope](../adr/0008-release-scope.md). Project decision record, December 2026.

[2] [Budgeted evidence-driven investigation](../adr/0006-bedi.md). Read selection, evidence rules and abstention.

[3] [Lab broker and verifier](../adr/0007-lab-broker.md). Authorization, dispatch, verification and residual races.

[4] [OpenAPI v1](../../tests/contracts/openapi.json) and [state transitions](../../tests/test_domain.py). Versioned engineering contracts.

[5] [Detection evaluation](../implementation/diagnostics/P04-summary.md) and [scoring implementation](../../scripts/evaluate_detection.py). Seeds, splits, alert starts and window metrics.

[6] [Consolidated research synthesis](../../research/consolidation.md) and [development counters](../../research/p07a-development.csv). Includes ablations and unsuccessful variants.

[7] [LLM4Ops, Cloud-OpsBench](https://github.com/LLM4Ops/Cloud-OpsBench/tree/a38ef39616e1d1dfaa497948eb140ce5d58223cc). Public reference snapshot. [Associated paper](https://arxiv.org/abs/2603.00468). Exact equivalence with the paper release is unverified.

[8] [Engineering acceptance evidence](../implementation/diagnostics/P08-acceptance.md). CPU replay, prior failures, package inventory and residual risk.

[9] [P07 scientific disposition](../../research/p07-disposition.md) and [power enumeration](../../research/p07_verify.py). Archived feasibility decision.

[10] [EVID-01 results](../../research/evid-01/results.md). Matched-cost comparison and coverage failures.

[11] [P09 acceptance report](../implementation/diagnostics/P09-acceptance.md) and [hosted demonstration](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340534341). Timing and recovery evidence.

[12] [Operations guide](operations.md), [release ledger](release.md) and [provisional course mapping](../implementation/COURSE_REQUIREMENTS.md). No official grading rubric was supplied.
