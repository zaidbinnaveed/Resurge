# P09 | System demonstration acceptance report

**Demonstration completed in the isolated educational lab.** [PR 9](https://github.com/zaidbinnaveed/Resurge/pull/9) awaits owner review. No P10 work or production deployment is authorized.

## Reproduce the presentation

Run `python -I scripts/demo.py` from the project root. The [archived transcript](P09-demo.txt) is the sanitized terminal block emitted by [job 165191764324](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340534341/job/165191764324) for [52c0a08](https://github.com/zaidbinnaveed/Resurge/commit/52c0a085da489d21b0623776d2d528e975d47e45). The [walkthrough](../phases/P09-demonstration.md) explains each decision. Offline playback reads a text file and performs no system operations beyond displaying it. A later CI rerun can have different timings.

## Observed evidence

[Bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340534359) and the [live backend demonstration](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340534341) passed. The cumulative suite passed 125 tests in 14.74 seconds. Eleven new presentation tests include rejection of missing stop evidence, mismatched revisions, conflicting decisions, duplicate runs and invalid timing. Synthetic tests supply no demonstration measurements.

1. The separate CLI fixture created and queued an incident, exercised the worker and verified the diagnosed state, evidence and audit in 1,536.7 ms. The API denied an anonymous read and an auditor write. The p95 of 100 authorized serial reads was 2.717 ms.
2. Each payment disruption generated three HTTP 503 samples. Two alerts resolved to one incident. Two gateway references evidenced symptoms. BEDI abstained with missing_mechanism in all four trials. The operator-controlled injection and separately authorized recovery never counted as a correct automated diagnosis.
3. The namespaced reader could neither list monitoring pods nor create a ConfigMap. Admission refused a substituted revision in each trial. After reconciliation to the expected Git revision, each restored probe returned five successful responses.
4. Three normal verifications closed successfully. The fourth rejected closure despite functional success. The stop test denied redispatch after revocation. This demonstrates escalation under an intentional control, not a failed physical restoration.

|Trial|Observation elapsed|Total elapsed|Independent decision|
|---|---:|---:|---|
|1|7.799 s|17.199 s|Recovered|
|2|7.846 s|17.246 s|Recovered|
|3|7.838 s|17.152 s|Recovered|
|4|7.862 s|17.199 s|Escalated by rejection control|

Both elapsed intervals begin at injection and include probe scheduling. These are four runs of a single scenario, with no claim about production throughput or generalization.

## Controls and approval boundary

The [image inventory](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340534341) (artifact 18482921808, subject to sign-in and retention) and scan showed zero critical matches. The six high lab matches and five high database matches were identical by package, version and advisory to the accepted set. The [mitigations](P08-acceptance.md) and scope restrictions remain binding. No additional exposure or production use is accepted. The workflow publishes only the bounded walkthrough in its summary. Existing restricted logs and artifact retention rules still apply.

The owner authorized [PR 7](https://github.com/zaidbinnaveed/Resurge/pull/7) and [PR 8](https://github.com/zaidbinnaveed/Resurge/pull/8). The merged checkpoints passed their respective [main research closure check](https://github.com/zaidbinnaveed/Resurge/actions/runs/53339430554) and [main engineering check](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340345406). PR 8 also passed [fresh CI against main](https://github.com/zaidbinnaveed/Resurge/actions/runs/53339507298) before merging.

The [scientific closure](../../../research/p07-disposition.md) stands unchanged. P09 added a presenter, evidence checks and documentation. Existing runtime, research and broker implementations remain unchanged. Owner review of PR 9 and separate P10 approval are the next decisions.
