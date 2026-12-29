# LEARN-04 | 2026-12-29 | Direct evidence wins

[Locked acquisition 7bad938](https://github.com/zaidbinnaveed/Resurge/commit/7bad9382d96537b6d669096185cb44f0dbe81302) and [analysis 911f396](https://github.com/zaidbinnaveed/Resurge/commit/911f39658cc1e25e4dd7ac09b2f544652bd13276). Parent ff0da608af67abe3eee0f3b0d9cb714b46242f94. See [protocol](plan.md), [manifest](manifest.json), [recorded observations](observations.json), [collector](collector.json), [rankings, curves and calibration](metrics.json), [parameters](parameters.json.gz), [query traces](queries.json) and [repeat costs](repeat-costs.json).

## Decision

Reject incremental superiority, adaptive efficiency and reliable calibration. The predefined learned system with refusal evidence scored 26/30 against 29/30 for direct evidence. The paired difference was -10.0 percentage points (95% batch bootstrap interval -26.7 to +6.7). It corrected one direct miss and lost four direct hits. Ten validation batches share a node and generator. The percentile interval cannot quantify application or infrastructure diversity. No model promoted. Retire all 40 batches from fresh evaluation.

Hosted acquisition produced 120 complete trials in 40 sequential configurations with fresh pods, separate scratch and two competing services. Every challenge included a benign pause on one service. Training used 45 trials, development 15, calibration 30 and validation 30. Validation changed request structure to two concurrent loopback requests per operation, CPU quotas and intervention severity. All development trials happened to use overlapped processing. These are application execution variants on one image. They cannot establish transfer to an independent production architecture.

## Model choice and observability

Boost and logistic each scored 14/15 on development. Boost won by the predefined multiclass Brier tie break (.0867 versus .1187). Forest reached 13/15. Boost training accuracy was 100% at 15, 30 and 45 cases, development 66.7%, 93.3% and 93.3%. Increased training size past 30 gave no additional development hits. Curves in metrics.json store training prefix size, prefix accuracy and development accuracy. No earlier rollout or benchmark data entered fitting.

Validation counts below include healthy and unfamiliar cases in the denominator. Each class has five cases. Top-k measures exact joint candidates. A healthy decision has a unique candidate without a service. Refusal was absent from fitting and selection. The explicit refusal override uses measured connection errors, so its five extra hits do not demonstrate learned zero-shot recognition.

|Arm|Top 1|Top 3|Top 5|Sync|File limit|Delay|Abort|Refusal|Healthy|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Logistic|18|25|25|3|5|3|3|0|4|
|Forest|20|25|25|3|5|3|4|0|5|
|Boost|21|25|25|3|5|3|5|0|5|
|Logistic plus override|23|30|30|3|5|3|3|5|4|
|Forest plus override|25|30|30|3|5|3|4|5|5|
|Boost plus override|26|30|30|3|5|3|5|5|5|
|Direct evidence|29|30|30|5|5|5|4|5|5|
|Boost plus override without maxima|27|30|30|3|5|4|5|5|5|

All four selected-system errors falsely declared health. Two low-strength sync interventions (batches 32 and 34) shared the target with benign pauses. Two slow responses (30 and 32) had pauses on the peer. Direct evidence missed one weak reset in batch 38, also reporting healthy. Removing maxima recovered one delay hit. These are exploratory explanations. No thresholds were adjusted. The clearest research opportunity is weak-signal discrimination alongside misleading symptoms. The direct comparator sees highly specific error and byte counters generated close to the intervention. These results do not imply superiority over broad diagnostic benchmarks.

Actual file-size errors occurred under a process-local soft limit. Writes were bounded inside emptyDir. Resets arose from loopback TCP aborts, with baseline abort noise. The abort observation bucket can include other socket errors. Delay is application response latency. No claim of volume exhaustion, physical I/O saturation, multi-node loss or host networking failures.

## Investigation efficiency

First pass medians and p95 below are milliseconds per validation trial including decisions, feature extraction and scoring. Calls are actual indexed queries against a local read-only SQLite telemetry database. Payloads omit identifiers and labels. Direct evidence reads both mechanism groups without the client read. The two-call learned policies start with client data. One interleaved traversal per pass limits timing inference.

|Policy|Hits|Calls total|Bytes|Median|p95|Repeat median|
|---|---:|---:|---:|---:|---:|---:|
|Client only|10|30|5374|.924|1.051|.925|
|Fixed file|19|60|9703|1.018|1.109|1.029|
|Fixed TCP|22|60|10463|1.077|1.154|1.084|
|Random|20|60|10104|1.045|1.139|1.040|
|Expected information gain|20|60|9776|1.913|2.051|1.946|
|Full|26|90|14792|1.196|1.299|1.216|
|Direct evidence|29|60|9418|.307|.346|.309|

Information gain selected storage 27 times and TCP three times. It missed every refusal. Its estimated reduction was .318 nats. The extra inference step outweighed the saved read. Full minus adaptive was +20.0 points (paired interval +6.7 to +33.3). Full minus fixed TCP was +13.3 (+3.3 to +23.3). Removing TCP also removes access to the explicit override. The pure client, file-addition and TCP-addition versions scored 10, 19 and 17 respectively.

Separately, 123 real kubectl polling calls across 40 batches had a median 73.96 ms and summed to 9.181 s with 6,913,089 response characters. These are collector-wide pod status requests, excluding polling sleeps. They are not selectively executed Kubernetes policy calls. No live cluster latency reduction is claimed. queries.json stores both runs in validation order, each trace containing group/bytes/query nanoseconds, total nanoseconds and expected gain. collector.json stores batch and elapsed ms/character-count pairs.

## Calibration and selective risk

The selected hybrid had 25 correct and five incorrect calibration outcomes across ten fresh batches. Its sigmoid increased validation Brier from .093 to .112, with five-bin ECE .046. At .8 it accepted 26, including three errors (86.7% coverage, 88.5% conditional accuracy, 10% all-case incorrect, 13.3% abstention). Direct evidence calibrated on 27 hits and three misses. Its Brier improved from .090 to .033, ECE .057. It accepted all 30 with one error. Pure boost and adaptive both abstained on every case. Their conditional accuracy is undefined.

|Risk at accepted count|8|15|23|
|---|---:|---:|---:|
|Direct|0%|0%|0%|
|Full hybrid|0%|0%|8.7%|
|Fixed TCP|0%|26.7%|26.1%|
|Adaptive|12.5%|26.7%|34.8%|

Fractional tie rule applied. Small groups and five examples per family do not justify a reliability claim. All-arm confusion matrices in metrics.json use true rows and predicted columns ordered sync, quota, delay, reset, refusal, healthy. No official ECR or independent evidence adjudication was performed.

## Reproduction and checks

Use Windows CPython 3.12, repository dev dependencies and [isolated wheel setup](../learn-03/results.md) with [hashes](../learn-02/wheels.txt). From the repository root with artifacts directory available and the wheel target on PYTHONPATH run

    python -m pytest -W error -q scripts/learn02_checks.py scripts/learn03_checks.py scripts/learn04_checks.py
    python scripts/learn04.py

The script prints metrics and writes parameters and timings in artifacts. Parameters use the [LEARN-03 numerical tree layout](../learn-03/results.md), plus learned action tables. Calibration coefficients are in metrics.json. Observation SHA-256 over LF bytes eb0b5ee5d480adf777944ede0f9c2329aa8c6249a8d6d9f4d0643498379c700d. Parameter SHA-256 over decompressed JSON 41443a60d8acc62e458b5fa3408d99e812c7b1c0a620b98c0d84173b4c0ab99b.

Both passes matched for all predictions, confidence, query choices, decoded payload lengths, expected gains and decompressed model arrays. Single CPU worker, no GPU or LLM. Analysis used 1.906 and 1.875 CPU s, peak working sets 132,898,816 and 132,661,248 bytes, excluding acquisition, input loading and final serialization. Selected full fit took .128 s wall time. Summed measured probe process CPU was 25.46 s. Initial synthetic checks exposed inaccessible temporary directories and an empty test development slice. Switched to scoped temporary files and corrected the test.

[Hosted Kubernetes acquisition and integration](https://github.com/zaidbinnaveed/Resurge/actions/runs/52580022898) and [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/52580022929) passed with cluster cleanup. The final workflow removes the one-run switch. Local isolated PostgreSQL 16.2 passed 113 cumulative tests in 27.94 s with 100% domain branch coverage. Thirteen isolated learning checks, Ruff, strict mypy, 24 sealed cases per replay adapter, 45-package locked audit and six isolated package hash and version advisory checks passed.
