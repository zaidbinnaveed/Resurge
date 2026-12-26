# P05 | Development diagnostics

## Hosted cumulative integration

[Linux job](https://github.com/zaidbinnaveed/Resurge/actions/runs/51994166958/job/160759065013) on 7dcded4 passed 65 tests in 8.66 s, CLI, migration, restore comparison and dependency audit (45 packages, no known findings). Cross-namespace GET and ConfigMap POST denied with HTTP 403. Three 503 responses produced two alerts and one incident. One gateway read linked two references. Audit readback confirmed missing_mechanism. P03 escalated with zero findings and the restored control returned five receipts and one finding. Node snapshot 20.83% CPU and 1.553 GiB RAM. Kind node and Compose resources removed.

The hosted reader uses a static topology and a single candidate. It never calls the model or scorer. The separate Windows path uses pinned observations and the local model. Neither path establishes live root cause accuracy. The proposed method remains exploratory. Revisit the cause taxonomy, independent evidence sources and action reliability on additional development data before freezing any confirmatory study.

## Negative result

Protocol bf3cbb3 preceded P05 scoring. P02 had already exposed these two development outcomes. Fixed structured Qwen, deterministic status, graph rank, generic signature lookup, cost-aware ungated Qwen and BEDI v1 all scored JRA, component and fault accuracy zero on both cases in both repeats. ECR 0 on d14 and 1 on d22. Zero repeated or invalid calls. Each returned one answer after two reads (three scored steps). The deterministic arms reuse the same two reads, consume no model tokens and differ only in interpretation on these cases. Graph and list identify the same sole abnormal pod. These are weak ablations of search. No reserved evaluation.

|Case|Graph nodes/edges|Tokens in/out per Qwen call|Fixed seconds|Cost-aware seconds|ECR|
|---|---|---|---|---|---|
|d14|22/11|99/25|4.435, 4.706|3.507, 3.649|0|
|d22|96/51|87/26|4.446, 3.523|3.340, 4.065|1|

Prompt hashes, calls and token counts matched across paired arms. Gated decisions reuse ungated calls. Always running fixed first confounds latency. Peak sampled model RSS 958382080 bytes. Minimum sampled available 466251776 bytes. No speed claim. Original local trajectory artifacts/bedi-09066aceeb6b4436bd00a026397701c3.jsonl SHA256 b4dba61bbf3f089a2dcfc2d8f86b82312fc20c84f8658f0ff1ec7d8530cb5658.

V1 incorrectly treated status and description as corroboration even though each repeated one symptom. Both wrong answers passed at synthetic reliability .886. After observing this defect, exploratory v2 required distinct payloads and a specific mechanism signal. It abstained on both, coverage 0/2, two scored steps, unchanged JRA and ECR. This post hoc change shows no diagnostic improvement. Original arms repeated unchanged. Fixed d14 3.480/3.255 s, d22 3.856/3.237 s. Shared policy d14 3.537/3.608 s, d22 3.006/4.012 s. Peak RSS 958873600 bytes. Local artifacts/bedi-644d73d248ea4bbb98c1c215c611672d.jsonl SHA256 e533e01951a2185f02da5efeaf52ad0508307c47b4a39808eb489f9c6683c28a.

## Calibration and limits

Synthetic seed 501, 2000 trials. Uniform generic cause including unknown, 10% shared substitution, then each channel follows that latent cause with probability .8 and otherwise samples a random cause. Unknown votes represent missing support. Beta(1,1) smoothed correctness for one and two agreeing votes was .416 and .886. Independent seed 502, 2000 trials. 1396 unambiguous cases yielded conditional Brier .11577. At .80 cutoff 1226/2000 passed the vote threshold, 1095 correct. This tests the simulator only. Neither the graph priors nor the .85 action reliability are fitted to Kubernetes. Unknown, contradictory and mechanism checks further restrict actual coverage.

## Integration and recovery

Initial sandbox temporary input creation failed before inference. Empty bedi-f215d07572f24589bd7060ad13aa4ab7.jsonl retained. Approved offline rerun succeeded. The first PostgreSQL connection assumed the Compose database name. Queried the existing disposable instance and used its migrated postgres database on loopback port 55329. No database recreated. Windows Python 3.12, 65 passed in 17.80 s (artifacts/p05.xml), eight isolated parity controls passed, lint, format and strict types passed. Two local synthetic trigger sequences exercised P04 detection, P01 idempotency, scoped P02 leases, graph, CPU inference, persisted audit readback and isolated official scoring. Both escalated for missing mechanism. The trigger is a routing fixture, not telemetry collected from those snapshots. PostgreSQL stopped cleanly.

Reproduce from repository root with PYTHONPATH=src, the P02 verified local artifacts and locked environment. Run python scripts/bedi_smoke.py for both gates. Run python scripts/evaluate_detection.py then python scripts/bedi_integration.py only against the local disposable migrated instance with lab scope and ephemeral operator and auditor keys. Use bash scripts/check-p01.sh --lab on Linux for the hosted path. No model weights, credentials, raw logs or labels published.
