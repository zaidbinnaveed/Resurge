# REP-01 | Replica ordering under blocked rollouts

[Source](https://github.com/zaidbinnaveed/Resurge/commit/4bd0aa0f1e4791b7bc3baac679f0f6e43ee09436) · [hosted run](https://github.com/zaidbinnaveed/Resurge/actions/runs/52150122672/job/161258858544) · [sanitized evidence with plan and capture hashes](evidence.txt)

The reference indexes pod rows by suffix-derived application name. Later replicas overwrite earlier ones. Within the original slots of each application, order by (non-running, not ready, pod name), ascending, so the last row represents the highest priority. Preserve raw reads. All 24 original development listing line sequences stayed identical under this transform. This was a table audit without rescoring.

Two calibration deployments used missing binding and absent local image. Four other deployments used CPU, memory, placement and missing ConfigMap faults. Names, desired replica counts and injected mechanisms are disjoint across these groups. All share one disposable kind cluster and the same image. Mechanism families overlap earlier development research. These are fresh rollout instances, with one target per snapshot and no competing services. Independent benchmark transfer remains open.

|Natural order|Joint / 4|Answers|Gated correct / answers|Reads|Conditional Brier|
|---|---:|---:|---:|---:|---:|
|Fixed|0|4|0/0|33|.250|
|Weighted|0|4|0/0|36|.250|
|Reference hybrid|0|4|0/0|33|.250|
|Replica ordering|2|3|2/2|37|.111|

Reference joint hits varied from one to two when the abnormal row was placed first versus last. Ordering achieved two in both permutations. One of three ungated proposals was wrong. Eight extra counterfactual presentations do not increase the sample size. Without warnings the revised policy got one right and gated out all four. No healthy control produced an answer. No evidence of lower cost. Retain the ordering control for further tests. Reject the no-extra-reads hypothesis on these observations. A missing ConfigMap has no exact benchmark class. Treat it as an abstention opportunity and keep it in the all-case denominator.

Fit p(correct | supported) separately for both support states with (hits + 1)/(answers + 2) on natural-order calibration only. Revised probabilities are 2/3 and 1/3 from one example each. Original probabilities both 1/2. Conditional Brier is summed squared error divided by proposals. Different coverage and tiny samples prevent a calibration claim. No fitted score authorizes any decision. Official Cloud-OpsBench ECR is undefined for these rollouts.

Reproduce on a disposable GitHub Actions Ubuntu runner at the pinned source with RUN_REP01=1, LAB_REVISION set to that commit and bash scripts/check-p01.sh --lab. Use the existing kind bootstrap and restricted fixture role. Capture kubectl tables, warnings and deployment YAML before deleting the namespace. Only the offline evaluator receives the plan. The policy receives a namespace, list of applications and read adapter. Unavailable tools yield empty observations. Raw captures remain transient. Dynamic names, events, timing and natural order change between runs. The public evidence records the original hashes, aggregate counts, total policy nanoseconds and calibration buckets. No model calls. Hosted 107 tests, Kubernetes denials, cleanup and 45-package dependency audit passed.
