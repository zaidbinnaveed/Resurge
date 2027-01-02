# Presentation and technical viva

**Suggested format** — eight slides and a short terminal demonstration. Adjust the timing to the actual presentation slot. The official rubric and deadline were unavailable.

## Presentation outline

|Slide|Visual or evidence|Point to make|
|---|---|---|
|1 · One failed payment|Gateway → checkout → payment|A 503 establishes impact but leaves several possible causes. Ask what evidence would justify a change.|
|2 · Two decision paths|Figure 1, [technical report](Resurge.pdf), page 3|Trace the incident into PostgreSQL. Follow the separate grant into the broker. No model-to-executor path exists.|
|3 · Durable execution|Figure 2, page 4 and [state tests](../../tests/test_domain.py)|Show how an idempotency key prevents duplicate requests and how a generation fences an old worker.|
|4 · Anomaly detection|Page 6, detection table|Explain the fifth-neighbor distance and two-sample rule. Point to the five missed pressure episodes.|
|5 · Diagnostic evidence|Page 7, development table|Compare 22/24 with 21/24. Show how 17/17 conditional correctness and 17/24 overall accuracy can both be true.|
|6 · Research integrity|Page 8, eligibility analysis|Explain why 114 potential groups cannot satisfy the 180-group lower bound under the specified stress assumptions. No reserved trial occurred.|
|7 · Demonstration|[Terminal recording](demo.cast) and [walkthrough](../implementation/phases/P09-demonstration.md)|Run the archived CLI. Pause at trial four. Ask why a healthy service did not produce a successful closure.|
|8 · What remains open|[Security assessment](../implementation/diagnostics/P08-acceptance.md) and [release record](release.md)|Discuss trust in the runner, residual package findings, single-scenario limits and the absence of production authorization.|

## Demonstration script

1. Open the [hosted P09 job](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340534341/job/165191764324) and show the source revision. If offline, show the [archived text](../implementation/diagnostics/P09-demo.txt). Say which is being shown.
2. At the repository root run `python -I scripts/demo.py`. This replays an archived result. It does not recreate the cluster. The CLI fixture and the Kubernetes exercise are separate.
3. Identify the 401 and 403 checks. Explain why two alerts refer to one incident. The diagnostic path recorded missing_mechanism and escalated.
4. Trace the authorized selector correction and fresh receipts. Three normal verifications passed. A deliberate rejection control prevented the fourth closure. The stop check then prevented another dispatch.
5. Conclude with the [research comparison](../../research/consolidation.md). Distinguish development replay accuracy from real-time diagnosis and from a separately controlled recovery. Never project raw logs, secrets or evaluator data.

## Technical viva

**1. Why use PostgreSQL instead of a separate message queue?**

Transactions can coordinate idempotency, state changes, jobs, evidence and audit entries. This simplifies a single-worker system but makes storage a shared availability dependency.

**2. What happens when a worker loses its lease?**

An expired job can be reclaimed. The generation changes, so a stale completion cannot commit under the old lease. Remote writes still need a separate reconciliation mechanism.

**3. What is the difference between liveness and readiness?**

The process can answer liveness while storage is unavailable. Readiness checks the database and expected migration. A sanitized 503 signals that requests depending on storage should wait.

**4. Why does a 503 not identify a root cause?**

A routing fault and a downstream timeout can present the same symptom. Even two records can be correlated. The investigator lacks evidence of the mechanism and abstains.

**5. Is the detector a classifier trained on failure labels?**

The reference consists of healthy points. It scores scaled distance to the fifth neighbor and calibrates a threshold with separate healthy data. Failure labels are used for evaluation.

**6. How can 35/40 episodes be detected with only 74.25% recall?**

Episode detection counts a fault once when it triggers. Window recall counts every missed positive interval, including the first window of a two-sample trigger.

**7. What does the 91.67% figure mean?**

Both the top component and cause were correct on 22 of 24 exposed cached cases. The cases informed the design. The best alternative got 21. The one-case difference does not establish independent superiority.

**8. Why not simply test the other 730 cases?**

730 is an upper bound before removing related cases. Shared families violate a naive independence assumption. Under perfect dependence within a group and 30% discordance, even the generous group ceiling is inadequate. The project closed the route before reserved access.

**9. Does a correct diagnosis grant permission to repair?**

No. The broker checks a separate short-lived approval bound to the action, target, evidence, revision and verifier. A read-only diagnostic process cannot create that grant.

**10. What does the negative control prove?**

The workflow can reject closure even after successful transactions. It does not prove every unsuccessful repair will roll back. Uncertain effects require reconciliation and unresolved cases escalate.

**11. Why is the verifier called independent if the runner is shared?**

It checks state and new receipts separately from the dispatch result. This is functional separation. A malicious administrator or compromised shared host can defeat the trust assumptions.

**12. Is a clean Python audit sufficient?**

No. Operating-system libraries can remain vulnerable. The two image scans retained eleven high package matches across three advisories. Acceptance is limited to the mitigated educational lab.

**13. Would this system be safe to deploy to production?**

Production readiness has not been established. The evidence covers one workload, short verification windows, one-node infrastructure and serial load. Production authorization is expressly excluded.

**14. What would you show a reviewer first?**

The deliberately escalated fourth trial, followed by the supporting job and source revision. It illustrates the central design decision that useful behavior, adequate evidence and permission to act require separate checks.
