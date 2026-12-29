# LEARN-03 | 2026-12-29 | Evidence helped inside the fixture

[Acquisition 916953f](https://github.com/zaidbinnaveed/Resurge/commit/916953fa75825b0bf1c1c6a57297854b9322410f) and [analysis 0403f53](https://github.com/zaidbinnaveed/Resurge/commit/0403f53be19532b0067970622266e77139431b59) preceded scoring. See the [locked plan](plan.md), [manifest](manifest.json), [numeric captures](observations.json), [metrics and ranked hypotheses](metrics.json) and [parameter arrays](parameters.json.gz).

## Decision

The selected logistic ranker gained four joint hits over its symptom-only counterpart. The paired difference was +16.7 percentage points (95% batch percentile interval +4.2 to +33.3). This meets the predefined fixture criterion. Three of six validation batches improved and three tied. With only three nonzero differences, an exploratory two-sided exact sign test gives p=.25. The bootstrap interval is fragile. There is no independent system replication. Retain the acquisition approach for research and reject promotion of every model and confidence gate.

All four enriched global arms reached 16/16 on development at full fit. The locked tie order selected logistic regression. It lost six hits to exploratory boosting (difference -25 points, paired interval -50 to -4.2) and one to direct evidence (-4.2, -16.7 to +8.3). These comparisons do not justify switching the winner after validation. Retire the entire batch set from fresh evaluation.

## Joint outcomes

Each row uses the same 24 validation trials. The fault columns count joint hits out of six per intervention. Read units are channel groups for both candidates, replayed offline. The acquisition job measured all channels. No live wall-time saving, evidence closure, unsupported diagnosis rate or official Cloud-OpsBench metric is inferred.

|Arm|Top 1|Top 3|Top 5|CPU|Disk|Delay|Omission|Groups|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Logit client|12|20|22|5|2|3|2|1|
|Logit global|16|21|24|5|5|3|3|4|
|Forest global|18|24|24|5|5|3|5|4|
|Boost global|22|24|24|5|6|6|5|4|
|Pairwise global|16|22|23|5|5|3|3|4|
|Strict marginal|16|22|23|5|5|3|3|4|
|LEARN-02 logistic heads refit|16|22|23|5|5|3|3|4|
|LEARN-02 forest heads refit|19|23|24|5|5|3|6|4|
|Direct probe changes|17|24|24|5|5|3|4|3|
|Client plus contradiction rule|14|22|24|5|3|3|3|4|
|Random extra group|12|19|23|5|3|1|3|2|
|Expected information gain|17|21|24|5|5|3|4|2|

The full logistic model found 22 services and 18 mechanisms. Its eight joint errors include six mechanism misses on correctly localized cases. Global ranking recovered the last top-five miss of strict staging but lost one top-three hit. The hybrid improved on symptoms but lost to direct changes. Removing CPU, storage or UDP individually left joint accuracy at 16, with different mistakes. No one channel is proven necessary. Forest and boosting gained 7 and 12 hits over their own symptom arms respectively. These are secondary comparisons without multiplicity correction.

Information gain chose CPU once, storage 11 times and UDP 12 times. Mean expected reduction was .320 nats under training likelihoods. This is a model estimate. Actual fixed alternatives adding CPU, storage or UDP got 12, 16 and 15 hits. The adaptive arm beat the best fixed choice by one case and used half the groups of the enriched ranker. The difference from full logit was also one case. No evidence of broad policy superiority.

## Observability and limitations

Every randomized validation quota happened to be 150 millicores. Five batches drew the heavier workload. All 24 validation target containers throttled, including all 18 non-CPU targets. The median ratio of challenge CPU consumption to nominal quota over elapsed time was .993. Across the full study 57/96 targets throttled, including 24/24 CPU interventions. A binary throttle flag alone cannot discriminate the shifted workload. Each service ran 24 operations per phase. Median challenge CPU consumed was 249 ms under CPU load versus 105 ms during the disk intervention. Median process write bytes were 393,216 versus 1,376,256 respectively. The throughput measure is process writes per elapsed time. Disk sync blocks include application work. No claim of physical disk saturation or unschedulable placement.

Delay and omission trials both had median 6.5 missed or mismatched reply attempts. Median successful exchange duration was 7.96 ms versus 1.46 ms. Three delay trials were classified as omission. The 28 ms client timeout, retries, late datagrams and scheduler contention can produce symptoms without deliberate drops. Loopback faults were emulated in user space. No kernel packet-loss, TCP retransmission, connection-failure, block queue or host I/O wait counters were collected. These require a separate appropriately scoped source. No host-level read or networking privilege was added.

The generator changes work directly, so bytes written and CPU consumed are particularly close to the intervention. The study tests recognition of these perturbations under quota and intensity shift. It cannot establish transfer to unfamiliar deployments, unrelated mechanisms, healthy-only incidents or real outages. The two services share a pod and the four concurrent trials share a node. Treat six validation batches as the highest available resampling units. Do not count service phases or operations as independent incidents.

## Calibration and costs

All 16 logistic calibration outcomes were correct. The locked fallback assigned every validation case 17/18 confidence. It accepted 24 at .8, with eight incorrect. Brier .299, ECE .278 and fractional-tie risk 33.3% at 25%, 50% and 75% coverage. Boosting also used that constant. Its lower ECE .028 cannot establish selective ability. The CPU-only addition accepted three cases, all wrong. Full per-arm confusion matrices, confidence vectors, risks, ablations and curves are in metrics.json. The next design needs calibration workloads spanning the shifted quota range.

Windows CPython 3.12, CPU-only, single worker. End-to-end analysis excluding data loading and final serialization took 1.734 and 1.719 CPU seconds with peaks 133,312,512 and 133,513,216 bytes. Results and decompressed parameters matched exactly after excluding timings and peak memory. Selected fit CPU rounded to zero at timer resolution. Batched scoring averaged .00235 ms per trial, excluding extraction. Boost fit used .125 CPU seconds and .0113 ms per trial. Summed probe cgroup usage was 31.90 CPU seconds over 177.84 service-phase seconds with overlap. No GPU or language model.

## Diagnostics and reproduction

The [hosted acquisition job](https://github.com/zaidbinnaveed/Resurge/actions/runs/52576462416) emitted all 96 records, then failed during the separate Argo Redis pull with Docker Hub HTTP 429. The disposable node was deleted. Do not rerun acquisition to replace any measurements. The final workflow restores normal integration with the fixture switch off. Local checks passed 113 cumulative tests on isolated PostgreSQL 16.2 (32.60 s, 100% domain branch coverage), eight isolated learning checks, Ruff, mypy, 24 transcripts per adapter, 45-package audit and six research wheel integrity and version advisory checks.

Use the [LEARN-02 wheel setup](../learn-02/results.md) and repository dev environment from the root. The experiment requires no cluster or credentials for replay.

    python -m pytest -q scripts/learn03_checks.py scripts/learn02_checks.py
    python scripts/learn03.py

The second command prints JSON and writes artifacts/learn03-parameters.json.gz. Parameter SHA-256 over decompressed JSON is 64bd35cfcbf424f3ea91d0905c8ac52f6375652112818a0a6a99587086917a14. Observation SHA-256 over LF bytes is 7e05bf85d2caa75b47a7995b20e487542e9c63cc2507582fc46248ca0b0ba103. The manifest joins by batch and slot. Calibrators are in metrics.json. Linear arrays store coefficients and bias. Trees store left and right children, feature, threshold and value arrays in estimator order. Boost trees flatten round first then class. Historical source and results remain unchanged.
