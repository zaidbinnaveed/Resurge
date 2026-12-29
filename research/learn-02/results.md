# LEARN-02 | 2026-12-29 | Reject promotion

[Locked source 138edfc3510975917c2b15801932db2c00524adb](https://github.com/zaidbinnaveed/Resurge/commit/138edfc3510975917c2b15801932db2c00524adb) and [protocol](plan.md). [Manifest](manifest.json), [full results](metrics.json), [hosted observations](hosted.json), [Windows wheel pins](wheels.txt). Results SHA-256 e74b9283fce93341c2171bb1c3792e2266848dd99e139b9d354330e62bb1fdc3. The scripts and fixed package versions reconstruct the estimators without loading serialized code.

## One cross-application transfer test

Train Ticket is now exposed. All 125 targets were generated. Logit, forest and pair tied at 36/50 on development. The locked order selected logit. Against anomaly the difference was +12.0 percentage points (95% paired interval -6.4 to +30.4), against frozen weights +16.0 (+8.0 to +24.8), against forest -7.2 (-19.2 to +4.0). The primary criterion failed. Cluster resampling treats 25 service-mechanism groups as exchangeable. Shared services and topology limit inference. The forest result is exploratory.

|Arm|Joint hits /125|Service %|Fault %|Recall@3 %|Recall@5 %|Brier|ECE|
|---|---:|---:|---:|---:|---:|---:|---:|
|Frozen weights on aligned schema|26|64|22.4|30.4|39.2|.135|.058|
|Anomaly|31|59.2|36.8|45.6|51.2|.189|.048|
|Two-stage logit|46|65.6|52|65.6|65.6|.270|.210|
|Tree|31|47.2|44|39.2|47.2|.326|.374|
|Forest|55|73.6|52|73.6|73.6|.327|.295|
|Boost|50|66.4|52|65.6|66.4|.281|.224|
|Pairwise component|47|65.6|52|65.6|65.6|.267|.201|
|Hybrid|40|52|50.4|38.4|39.2|.242|.215|

With full coverage, logit missed the service 43 times and the mechanism on 36 otherwise correct services. Given the true component its mechanism head scored only 67/125. Strict stage ordering puts five mechanisms of the top service first, so Recall@5 equals component accuracy. Hybrid recovered 14 from legacy ranks 2-5, but legacy top-five limited it to 49 attainable hits. CPU and memory alone gave 29 hits. The adaptive rule requested every remaining channel in every case (5/5 groups). Reject the efficiency hypothesis. This is offline simulation, with no official ECR, unsupported conclusion adjudication or actual live read latency.

## Why the failure persists

Matrix rows are true classes and columns predicted classes in CPU, memory, delay, loss, disk order. These are mechanism predictions, independent of whether the target service matched.

    6  0  0  1 18
    0 25  0  0  0
    0  0  8 17  0
    1  0  6 18  0
   13  0  0  4  8

Frozen weights predicted memory 92 times on TT, including 24 CPU cases. Logit predicted memory only for the 25 actual memory cases. In SS the median normalized memory change during CPU incidents was .86, compared to .31 in OB and .07 in TT. Memory incidents saturated at 1 across systems. Thus changes that appear distinctive on one system overlap elsewhere. CPU and disk both saturated the CPU feature on TT. Both network faults saturated latency. The shared schema lacks direct disk and packet-loss measurements. These observations support a feature ambiguity hypothesis, without establishing causality. The next experiment should acquire independent disk I/O and transport evidence before expanding model capacity.

No eligible series triggered automatic differencing. Even SS CPU total series contained 50,157 negative steps across the study, inconsistent with assuming every sample was a raw cumulative count. Names alone cannot verify units, rate windows or latency quantiles. TT latency, error and load cells were about 61%, 87% and 60% missing, respectively, including channels absent on individual services. Missingness is explicit. Forced differencing and standard normalization each yielded 47 hits versus 46 for robust automatic or raw levels. No robust normalization benefit established. The aligned reimplementation changes time handling and aliases, so historical LEARN-01 numbers remain separate.

## Calibration and cost

Logit fell from 72% dev to 58% calibration and 36.8% validation. A sigmoid fitted on two historically exposed calibration services overestimated reliability. In the lower occupied bin, 87 cases averaged .562 confidence with .276 accuracy. In the upper bin 38 averaged .615 with .579 accuracy. Risk at 25/63/100 cases was 28/57.1/60% versus anomaly 72/74.6/73%. All arms abstained on all cases at .8. Conditional accuracy is undefined there. No confidence gate retained.

Curves store pool size, accuracy on all 150 training cases, dev accuracy, CPU fit seconds and batched prediction ms per case. Logit dev improved 62 to 72 to 72% at 30, 90 and 150 examples, while training-pool accuracy continued to 82%. Full logit fit 0.031 CPU s, batched heads 0.049 ms/case excluding feature extraction and sorting. Two Windows CPython 3.12 runs used 15.72 and 16.47 CPU s, 183,083,008 and 183,046,144 peak working bytes excluding acquisition/grid preparation. All non-resource fields matched. Single CPU worker, no GPU, LLM or fine-tuning.

## Integration and reproduction

The [hosted kind batch](https://github.com/zaidbinnaveed/Resurge/actions/runs/52573027051) passed. The [fixture](../../scripts/learn02_lab.py) recorded nine healthy baselines then eight concurrent blocked rollouts and one healthy control. Observations store Unix seconds, fixture name, follow-up flag, pod phase/ready count/status count/waiting reasons and allowlisted event tags. Missing Secret and ConfigMap had identical waiting states. Placement and impossible CPU/memory requests all had Pending pods. These are scheduling failures, not actual resource exhaustion. The bad path produced both 404 and connection refusal, illustrating why a warning alone is ambiguous. One shared batch, no independent accuracy claim. The one-run workflow switch was removed.

For Windows use the original development environment and run before the [protocol commands](plan.md)

    uv pip install --target artifacts/l02 --require-hashes -r research/learn-02/wheels.txt
    $env:PYTHONPATH="$PWD/artifacts/l02"

Blank timestamps initially failed conversion. The parser now coalesces time columns. An integer hybrid input truncated probabilities in an edge test, corrected before scoring. Four isolated checks and 113 cumulative tests passed (28.06 s, PostgreSQL 16.2, 100% domain branch coverage). Ruff, strict mypy, sealed replay of 24 cases per adapter, locked 45-package audit and PyPI version advisory checks on six isolated wheels passed. [Hosted bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/52573027061). Historical models, workflow permissions and remediation controls unchanged.
