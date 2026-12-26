# P04 development evidence

## Verified source 1eeb16d7a7d3e8ea1081ac71a0d57c6b57c4a5d9

The first publication approval timed out before execution. Retried with explicit staged paths, verified the diff and confirmed the remote SHA. [Hosted Linux job](https://github.com/zaidbinnaveed/Resurge/actions/runs/51990853078/job/160748491269) passed 61 tests in 10.13 s, CLI, migrations, PostgreSQL restore comparison, kind and audit of 45 packages with no known vulnerabilities. Dataset and model digests matched Windows. Observer cross-namespace GET and ConfigMap POST returned 403. Both healthy probes confirmed direct payment denial and three correlated scrape targets.

All 13 kind transactions measured. Five initial and five restored receipts succeeded without alerts. Three HTTP 503 responses took 1011, 1005 and 1005 ms. Alerts on samples two and three reused a single incident ID. The incomplete chain escalated with zero findings. Healthy and restored P03 operator controls each recorded one finding independently of alerting. Node snapshot 13.54% CPU and 1.59 GiB used. Node and Compose container, volume and network removed.

Applying two-sample persistence to the 72 local recorded measurements gave identical results for all methods. Each caught 12/12 episodes, 24 of 36 affected samples, zero false positives on 36 controls. These severe fixtures show no ML advantage. Probe batches verify routing and reset, not continuous streaming latency. Only the outage ran in kind.

## Synthetic comparison

Python 3.12. Seed 411 generates 20 healthy training runs and 10 healthy validation runs (400 and 200 windows). Seed 412 generates 60 disjoint test runs of 20 half-minute windows each. Every six runs share one workload setting across six scenarios. 400 positive and 800 negative windows, 6.667 healthy hours, no missing generated values. Labels and onset belong to scoring only. Model bytes are unchanged when test rows are removed. The independent replay corpus remains untouched.

Dataset SHA256 a0a4769ceaecbb22310624fb2c1db12d953db92551aee357f6a14898ffdfcf43. Model SHA256 9ed26b78df3cad58a1816239285c5ed72a427b89a3073c2e2bb745c35d05b26c. Cutoff 0.6725784203077703. Content-addressed JSON files in artifacts regenerate from the evaluation script.

|Method|TP/FP/FN|Precision|Recall|F1|AP|False starts/h|Delay s|Detected of 10 each, outage/config/pressure/latency|
|---|---|---|---|---|---|---|---|---|
|Fixed|90/0/310|1|.225|.367|.897|0|60|10/0/0/0|
|SLO|200/0/200|1|.500|.667|.912|0|76.55|10/10/0/9|
|5-NN|297/1/103|.997|.7425|.851|.922|.15|63.43|10/10/5/10|

Pressure overlaps normal timing. ML improves recall at the cost of one false start. Small simulated samples do not establish superiority.

## Iterations retained

Initial dataset(410, False, False) omitted fast traffic. Fixed/SLO/ML F1 .371/.701/.875, AP .934/.962/.954. Added faster workloads in dataset(411, True, False), F1 .367/.675/.830. Both used run modulo three for latency, coupling workload to scenario. Balanced test blocks and corrected slow fractions below 250 ms with a new test seed, retaining the second model. Local p04-first.json and p04-second.json preserve metrics. The first lint pass flagged dictionary constructors and imports. Applied Ruff fixes and checked again.

Windows targeted suite passed 19 tests initially and 27 in 15.13 s after expanding repeats, one DB integration deselected for hosted execution. Ruff and mypy passed. Local artifacts/p04-balanced.log and XML retain 72 HTTP measurements across 12 runs. Test-only payment handler overrides simulate 503, malformed receipt and 320 ms delay. Reserving all four worker slots exercises resource exhaustion. Context cleanup restores handlers and releases permits. Two successful receipts after every reset. The pressure fixture produces errors while synthetic pressure models subtler latency. Missing, late, duplicate, future, gapped, invalid and expired samples have dedicated controls.
