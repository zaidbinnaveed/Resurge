# P06 development evidence

## Integration attempts

Initial Git Bash syntax check failed creating its Windows signal pipe. Approved syntax checks passed. The first broker-only run passed 24 tests. [First hosted attempt](https://github.com/zaidbinnaveed/Resurge/actions/runs/51996677953) passed 89 tests in 10.39 s then failed before injection. Kubernetes CEL rejected a heterogeneous map containing both a revision string and a resource list. Split the expression into exact field count, revision and resource predicates. Retained independent admission and the substituted revision test.

[Corrected run](https://github.com/zaidbinnaveed/Resurge/actions/runs/51997102339) at a917cb2 passed 92 tests in 11.48 s. Four trials produced four different proposal digests, four rejected revision substitutions, four single dispatches and no observed duplicate or unauthorized effects. Three recovered, one forced rejection escalated despite restored receipts. The negative control tests closure logic, not an actual failed cluster recovery. All four P05 abstentions remained escalated separately. Staging namespace dry-run, identity restrictions, two observer denials, restore comparison, cleanup and dependency audit of 45 packages passed. Node snapshot 14.14% CPU and 1.589 GiB. See job logs for full digests, UIDs and timestamps.

Windows expanded suite passed 95 tests in 22.31 s with warnings as errors, lint, formatting, strict types and eight scorer controls. Local evidence artifacts/p06-local.xml. Two CPU integrations again scored JRA zero and ECR 0/1 with missing_mechanism escalation. PostgreSQL stopped. Local rollback controls tested a separately signed one-shot handler restoration, a timed-out revert and a persistently unhealthy response. The latter two escalated. Stop tests cover reserved, executing, verifying and rollback_pending restart boundaries. Logs measure milliseconds from injection through observation processing and final adjudication. These intervals include job scheduling and probe overhead.

## BEDI exploratory stress test

Run PYTHONPATH=src uv run --locked python scripts/bedi_development.py. Training seed 601 uses 4000 simulated cases. Development seeds 602 and 603 each generate 1600 more. Four topologies include cycles and disconnection. Each case presents two to four competing components, four possible cause families plus unknown, and separate simulated event and metric draws with missingness. Truth is separate from the decision input. Every policy receives the same two channel reads on one selected component with zero model calls. Require agreement, then apply a .90 threshold to Laplace-smoothed family correctness fitted separately per policy on training data only. Brier scores condition on agreement.

|Propagation|Selection|Correct / 1600|Wrong|Abstained|Wrong on unknown|Conditional Brier|
|---|---|---:|---:|---:|---:|---:|
|Expected|Fixed first|217|12|1371|4|.04976|
|Expected|Graph|341|8|1251|1|.02240|
|Reversed|Fixed first|286|10|1304|3|.03444|
|Reversed|Graph|233|8|1359|2|.03231|

The reversed stress test was added after inspecting the first results. Different seeds and case mix prevent attribution solely to edge direction. Graph selection trails fixed selection under shift. Synthetic channels share a simulator and cannot establish independent real-world corroboration. Read counts match, computation time is not matched. These are development controls only. Neither the simulator nor its calibration is deployed in the broker. The two real development replay failures and previous P05 limitations remain unchanged. No reserved labels or confirmatory comparison. Require broader development snapshots, independently sourced mechanism evidence, transfer calibration and matched upstream model budgets before P07 freeze.
