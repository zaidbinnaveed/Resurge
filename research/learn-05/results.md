# LEARN-05 | 2026-12-29 | Reject selective replacement

[Locked acquisition 81310ad](https://github.com/zaidbinnaveed/Resurge/commit/81310ad95d8828b984b74094cc14f2e4708c24bb) and [scoring 88affd0](https://github.com/zaidbinnaveed/Resurge/commit/88affd08fc2baa366ba2ac5ef897b398c79e2db2). See [design and thresholds](plan.md), [manifest](manifest.json), [telemetry](observations.json), [collector](collector.json), [metrics and rankings](metrics.json), [parameters](parameters.json.gz), [query traces](queries.json) and [repeat costs](repeat-costs.json). Parent 9b5671fe62bfd4439a133099908e13ce635fa47c. No promotion. Retire both validation cohorts.

## Primary result

The selective system corrected 14 direct errors but lost 15 direct hits. Its 94/144 versus 95/144 gives a paired difference of -0.69 points (95% interval -6.94 to +5.56). The lower bound misses the -5 point noninferiority margin. On the 108 preassigned difficult trials, selective got 62 versus 64, a difference of -1.85 points (-9.82 to +6.06). This also fails the five-point improvement objective. Clean cases were 32/36 versus 31/36. The design has limited power for small effects. Neither equivalence nor superiority is established.

Windows and Linux moved in opposite directions. Selective gained 11 hits and lost four on Windows, while on Linux it gained three and lost 11. Exploratory platform-specific differences were +9.72 points (1.39 to 18.06) and -11.11 (-20.83 to -2.78), respectively. For each post hoc interval, average selective minus direct hit indicators per batch and draw 4000 samples of 24 batches with replacement using a fresh NumPy default_rng(705). No multiplicity adjustment. One machine per platform, different application and request structures and a shared generator preclude isolating OS effects.

## Matched raw decisions

These are all-case joint hits, with coverage 100% before calibration. The difficult subset is determined by the generator, independently of scoring errors. Each platform has 54 difficult and 18 clean trials. Healthy is an explicit outcome. False healthy counts misses among 120 faulty trials, false alarms are among 24 healthy trials. Unsupported uses the preregistered direct probe proxy and includes both correct and incorrect decisions.

|Arm|Windows /72|Kind /72|All /144|Difficult /108|False healthy|False alarms|Unsupported|
|---|---:|---:|---:|---:|---:|---:|---:|
|LEARN-04 direct unchanged|41|54|95|64|29|7|38|
|Weaker healthy reference|43|56|99|70|15|11|20|
|Frozen LEARN-04 boost and override|30|49|79|51|37|3|58|
|Unconditional forest|54|38|92|64|31|6|71|
|Selective forest|48|46|94|62|26|10|50|
|Selective mixture|49|50|99|66|25|8|45|
|Selective without client|43|46|89|57|39|9|51|

The blend tied the strongest deterministic variant overall and trailed it on difficult cases. The weaker healthy reference reduced false healthy decisions but increased false alarms. These secondary findings do not change model selection. For the selective arm, 17 of 50 unsupported decisions were correct. Supported correct diagnoses fell from 85 to 77. The proxy favors direct rules and is not independent evidence closure.

## Failure analysis

The online gate bypassed inference on 52 trials. Only 40 were correct. Those 12 incorrect bypasses involved seven healthy controls and five non-listening endpoints. A large score margin did not guarantee a causal explanation. The gate does not see the generator's difficulty flag.

|Online state|Direct hits|Selective hits|Trials|
|---|---:|---:|---:|
|Decisive|40|40|52|
|Ambiguous|9|9|22|
|Incomplete|18|21|36|
|Contradictory|28|24|34|

By preassigned condition, selective versus direct scored 21 versus 19 on weak signals, 21 versus 18 on missing channels and 20 versus 27 on competing background writes. These strata differ from the online states. All Windows validation connections to reserved non-listening endpoints timed out at the client deadline (288/288). Linux returned explicit refusal on all 144 attempts. The same Windows timeout pattern occurred in training. Among 12 refusal trials per platform, unconditional forest got 12 on Windows and zero on Linux. Direct got zero and ten. Selective got seven and six. Counts use all archived telemetry for diagnostic inspection after scoring, including channels withheld from the policies. A non-listening endpoint is the controlled condition. An observed timeout by itself does not establish refusal. The next experiment should distinguish transport observations from mechanism labels and test cross-environment support before trusting a large margin.

## Training and calibration

Local serial and overlapped journal workloads supplied 96 training trials, 48 development and 48 separate calibration trials. Validation used new Windows parallel journals and hosted Linux kind SQLite transactions with readback. The Linux cohort is a single external execution environment. File budget rejection is an application control. Write counters are completed payload bytes. Neither measures an exhausted storage device. The unchanged historical scoring function is evaluated on this new observation schema. No historical trials were used for fitting.

The forest with triple weight for unresolved training cases won on development at 34/48 versus 33/48 for unit-weight forest and both logistic fits, and 30/48 for both boosting fits. Its selective training/dev curves were 83.33/68.75%, 80.56/70.83% and 84.38/70.83% for 48, 72 and 96 trials. The final prefix added no development hits. All curve points, multiclass Brier tie breaks, raw rankings, confusion matrices, action flags, reliabilities and per-platform metrics are in metrics.json. Matrices use true rows and predicted columns in sync, quota, delay, reset, refusal, healthy order. A correct mechanism can still have a wrong component.

The selective calibrator saw 31 correct and 17 incorrect calibration decisions. Brier improved from .185 to .179 on validation, ECE was .180. At .8 it submitted only 4/144, all correct and supported, with 97.22% abstention. This has little practical coverage. The direct arm submitted zero. The unconditional gate submitted 53 with two errors. Matched-coverage risk at 36, 72 and 108 submissions was 13.89%, 9.72%, 22.22% for selective versus 25%, 16.67%, 21.03% for direct and 0%, 2.78%, 25% for unconditional. Ties receive fractional credit. Reject a reliability claim.

## Investigation cost

Measured on local read-only SQLite with the same available channels for every policy. Includes missing query attempts, decoding, routing and inference. CPU inference runs once per invoked trial. Latencies are milliseconds per case, excluding offline calibration. Timings do not predict live Kubernetes policy latency.

|Arm|Calls|Payload bytes|Mean|Median|p95|Repeat median|
|---|---:|---:|---:|---:|---:|---:|
|Direct|288|39802|.355|.334|.472|.338|
|Weaker healthy reference|288|39802|.379|.359|.495|.357|
|Frozen|432|66261|1.044|1.039|1.301|1.063|
|Unconditional|432|66261|7.852|8.011|8.621|8.098|
|Selective|380|56615|5.180|7.706|8.521|7.014|
|Mixture|380|56615|5.095|7.449|8.588|6.994|
|Without client|288|39802|5.073|7.479|8.420|6.830|

Selective saved 52 model calls and 52 reads versus unconditional. Mean latency fell about 34%, but direct remained much faster. The hosted collector made 72 real status polls, median 56.98 ms, 4.508 s summed and 4,182,018 response characters. Collector waits and cluster startup are separate. queries.json stores both passes in validation order, each entry containing group names, payload bytes and query nanoseconds, then total nanoseconds. collector.json stores hosted batch and polling ms and character counts.

## Reproduction and checks

Use [LEARN-02 wheel pins](../learn-02/wheels.txt) and its [isolated Python 3.12 setup](../learn-02/results.md). Replay from root with artifacts directory present. No live credentials, cluster, local socket or new acquisition required.

    python -m pytest -W error -q scripts/learn02_checks.py scripts/learn03_checks.py scripts/learn04_checks.py scripts/learn05_checks.py
    python scripts/learn05.py

The scorer prints metrics and writes parameters and timings under artifacts. Parameter arrays use the [LEARN-03 layout](../learn-03/results.md). Decompressed parameter SHA-256 f077ae4bac022f39f639509d0e98956b598ac691af8f1861e5d5ab3aac160eaa. Observation SHA-256 over LF bytes a803609f8beb8047e29b54a4a41c164e366e7e2d3a535036f26813f262ba1e7a. Join by batch and slot. Records retain [LEARN-04 vector order](../learn-04/plan.md) with the changed payload-byte and application-ceiling semantics above. The scorer removes masked groups before populating the read-only store. The exact direct baseline blob is pinned in the protocol. A separate synthetic parity test verified the frozen numerical tree reader.

Both analysis passes reproduced all non-resource fields, decoded query lengths, query choices and decompressed parameters exactly. Windows CPU only, one worker, 11.781 and 11.828 CPU seconds, peak working sets 151,138,304 and 151,224,320 bytes excluding input loading and export. Selected fit .146 s wall time. Summed workload process CPU 13.13 s. No GPU or language model. The manifest preflight caught an incorrect draft batch offset before launch. One unscored local healthy smoke check preceded collection.

[Hosted acquisition and integration](https://github.com/zaidbinnaveed/Resurge/actions/runs/52583797357) and [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/52583797155) passed with cluster cleanup. The one-shot switch was removed. Local isolated PostgreSQL 16.2 passed 113 tests in 29.37 s, 100% domain branch coverage. Eighteen isolated research checks, Ruff, strict mypy, historical replay (24/24 per adapter), locked 45-package audit and six research wheel integrity and version advisory checks passed.
