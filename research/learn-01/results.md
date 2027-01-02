# LEARN-01 | 2026-12-29 | Reject

[Locked source 7d83f20215328e618465a082eb0e161e7f344bb6](https://github.com/zaidbinnaveed/Resurge/commit/7d83f20215328e618465a082eb0e161e7f344bb6) and [protocol](plan.md). [Full measurements and weights](metrics.json) SHA-256 dafe1999754de4a2c72fa999038eb0c7e00be07813d0f7171e68f1e26b8de95e. Each archive entry gives the SHA-256 of original bytes then the ordered manifest. Regenerate per-case evidence from the exact data.csv path and midpoint grid in load and extract. No raw data or trajectories redistributed.

## Transfer to Sock Shop

|Scorer|Joint hits /125|Top 3|Top 5|Accepted at 0.8|Correct among accepted|
|---|---:|---:|---:|---:|---:|
|Anomaly|30|66|72|0|0|
|Point 0.01|22|30|40|25|4|
|Point 0.05|25|25|25|59|18|
|Pair 0.01|25|80|94|7|3|
|Pair 0.05 selected|25|63|86|85|25|

The selected model reached 82.67% training and 68% development joint accuracy. Validation fell to 20% against 24% for direct anomaly, a paired difference of -4 points (95% cluster bootstrap interval -20.8 to +13.6). Both generated every target. All 100 top-one errors therefore occur in ranking. Component accuracy was 88% versus 89.6%, fault accuracy 20.8% versus 29.6%. All 25 joint hits came from memory. All five mapped channel headers exist in each SS data.csv. The 125 alternate simple_data.csv views were excluded. Masking load increased accuracy to 21.6%, latency to 20.8%, CPU reduced it to 19.2%, other masks left 20%. No single mask rescues transfer. Investigate service-relative normalization and mechanism confusion on development data before another independent test. Retire SS now. Do not select another arm from this table.

Ungated coverage 100%, incorrect 80% versus 76%. Selected calibration transferred poorly (Brier 0.504, ECE 0.599 versus 0.185 and 0.049). Reliability rows are occupied bins with count, mean confidence and observed accuracy. At 68% coverage, 32% abstention, conditional accuracy was 29.4%, 60 incorrect submissions (48% of all cases). At matched top 20% coverage, risk was 64% versus 80%. Ties use stable archive order and may bias that exploratory contrast. One calibration service is inadequate for reliability claims. No evidence validation stage, unsupported rate or official ECR available. One offline snapshot, zero tool calls or tokens. This is a custom RE1 joint metric. No comparison to official Cloud-OpsBench, live BEDI or ReAct.

## Diagnostics

Windows CPython 3.12.16, eight logical processors, 8.45 GB physical, 2.19 GB available at preflight. Single CPU worker, no GPU or LLM. First process 35.5 CPU seconds, 85,643,264 peak working bytes. Selected training including curves 1.73 CPU seconds. Mean ranking and scoring 4.70 ms versus 0.10 ms excluding extraction. Second process 28.875 CPU seconds, 87,416,832 peak bytes. All non-resource fields matched exactly. Limited independent training groups and no paired language tasks justify deferring fine-tuning.

First local suite omitted lab variables (100 passed, one failed, twelve errors). Fresh isolated PostgreSQL 16.2 with lab variables passed 113 tests in 38.51 s, domain branch coverage 100%. Both sealed adapters matched 24 trajectories. Ruff, mypy and 45-package uv audit passed. Local WSL returned installation help and no Docker, kind or kubectl was on PATH. No new local Kubernetes measurements. [Hosted lab workflow](https://github.com/zaidbinnaveed/Resurge/actions/runs/52571477636) and [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/52571477649). These checks do not validate the model on live incidents.
