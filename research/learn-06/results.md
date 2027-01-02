# LEARN-06 | 2026-12-30 | Stop targeted training

[Protocol and collection lock daa3f1b](plan.md) follows LEARN-05 at 61bba06. [Hosted Linux run](https://github.com/zaidbinnaveed/Resurge/actions/runs/52718262281). Scoring lock 9b6416e archived both datasets before evaluation and removed the temporary workflow. Retire all 72 validation pairs. No promotion or confirmatory use.

## Decision

The missing-channel logistic ranker gained one quota hit and lost four sync, three delay and two reset hits against the corroboration rule. All changes came from masked cases by design. The strongest deterministic comparator scored 106/144 against 98/144, a candidate difference of -5.56 percentage points (paired 95% interval -10.42 to -1.39). The lower bound misses -5. On 108 challenging cases the difference was -7.41 (-13.89 to -1.85), missing both improvement criteria. Against direct and weak-rule the overall gains were 12.50 and 9.03 points, but neither challenge interval cleared zero. See [paired intervals and training curves](metrics.json). Scenario bootstrap conditions on these two hosts and fixed workload mix. It cannot estimate uncertainty across deployments.

|Raw ranking|Windows|Linux|All|Challenge|Missing top 1 / top 2|Conflict|False healthy|False alarm|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Denominator|72|72|144|108|72|81|120|24|
|Direct|33|47|80|51|31 / 41|42|37|9|
|Weak-rule|36|49|85|55|35 / 41|46|25|12|
|Corroboration|46|60|106|74|50 / 57|60|0|21|
|Naive Bayes|42|50|92|63|40 / 49|52|0|21|
|Median logistic|46|51|97|64|41 / 51|59|0|21|
|Targeted hybrid|42|56|98|66|42 / 44|59|0|21|

Health requires complete observations, stable client and network medians, successful calls and stable writes. This excludes every masked healthy case. Zero false healthy came with only three healthy hits. The table counts forced first guesses including weak fallback hypotheses. They are unsuitable as alerts. A future evidence study should measure recovery and explicit unknown outcomes before considering more fitting.

## Calibration failure

All six arms submitted **zero** cases at .8. Error at this threshold is undefined. Independent SQLite transaction calibration comprised 24 scenarios paired across hosts. Each arm used a correctness logit on peak score, missingness, competition and normality. New arms capped disagreement, weak rule support or competition at .79. This conservative gate also suppresses legitimate cases. Historical rankings are unchanged, with new calibration. Fractional ties at fixed counts measure ordering only.

|Arm|Brier|Risk at 72|108|130|
|---|---:|---:|---:|---:|
|Direct|.213|23.61%|33.02%|39.74%|
|Weak-rule|.219|19.44%|32.46%|38.33%|
|Corroboration|.185|13.89%|17.59%|23.08%|
|Naive Bayes|.167|5.56%|23.15%|31.54%|
|Median logistic|.164|1.39%|17.59%|28.46%|
|Targeted hybrid|.170|8.61%|18.52%|26.92%|

## What the matched design resolved

The same x86-64 two-service fixture, 12 serial requests per window in validation, 50 ms deadline, interventions, seeds and loads produced 144 deadlines on Windows and 144 explicit refusals on Linux for the 12 non-listening scenarios per host. Counts include withheld telemetry for diagnosis only. This reproduces the LEARN-05 divergence with request structure held fixed. All 14 discordant pairs for the hybrid favored Linux, as did all 14 for the rule. Hardware, OS scheduling, filesystem and Python patch differ. No isolated OS effect or fleet claim.

The [probe](../../scripts/learn06_probe.py) records an ordered baseline and intervention followed by socket listening state. The [scorer](../../scripts/learn06.py) uses client changes, successful payload bytes, application rejections and distinct transport outcomes. A failed request alone cannot license a non-listening diagnosis. New arms require explicit refusal or a negative listener check. The replay reads that check only after ten failures (24 validation reads). This privileged local observation is available even when TCP counters are masked. The fixture captures it for every service. The historical rules lack this extra source, so their gap cannot be attributed solely to reasoning. A sustained failure could have other causes in real systems. Generic socket errors are imperfect reset proxies. Competition counts multiple scores above .25, including residual hypotheses. It can overcount correlated signals. Two windows cannot order concurrent causes.

Serial and overlapped journals supplied training. Held-out applications performed SQLite WAL key replacement with readback or compressed file appends. Completed bytes are logical payload. Quota is an application limit. Both applications share a generator and run as native processes with loopback dependencies. One local Windows machine and one hosted Ubuntu VM provide limited deployment diversity. A genuinely separate service implementation with independent liveness and recovery telemetry would address a remaining limitation. Current evidence does not justify further training.

## Replay and archive

Use [isolated Python setup](../learn-02/results.md) and [wheel pins](../learn-02/wheels.txt) with artifacts present. Run python scripts/learn06.py from root. Compare artifacts/l06-*.json with the corresponding files here. Both passes took .234375 process CPU seconds each excluding imports and produced byte-identical files. Windows acquisition used 141.80 s wall and 21.48 s CPU, Linux 44.08 and 2.03. A Windows temp permission failure preceded the first trial. The archived acquisition source at daa3f1b differs from current lab files only in lint cleanup.

[Windows](Windows.json) and [Linux](Linux.json) start with host metadata and end with elapsed and CPU seconds. Join each intervening seed with the [manifest](manifest.json). Each service has epoch, two LEARN-05 vectors and SO_ACCEPTCONN. [Traces](traces.json) alternate Windows then Linux per scenario, with rule eligibility for health, competition, listener reads, labels, scores and calibrated confidence. Sort scores descending with stable ties. Classes are sync, quota, delay, reset and non-listening per service followed by healthy.

[Weights](weights.json) retain each prefix, preprocessing, Bayes counts and calibration fits. Shared local classifiers use class 5 for normal and multiply service probabilities under a single-fault assumption. Logistic C=.5. Target uses missing indicators and only 48 masked executions at the final 96-execution prefix. Curves give prefix size, prefix accuracy and remaining training accuracy. Prefix composition changes, and no prefix was selected on validation. No retired data entered the experiment.

All 22 LEARN-02 through LEARN-06 research checks passed with warnings treated as errors in 42.18 s after resolving pytest cache permissions. Ruff passed for LEARN-06. The hosted collection job succeeded.
