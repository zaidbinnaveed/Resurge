# P07-A | Cloud-OpsBench development replay

Exploratory Windows CPU run, 27 December 2026. The 24 preselected development snapshots include both previously smoked incidents. They informed parser and ranking design. There is no untouched estimate, calibrated confidence, production policy change or authorization to act.

## What changed

The old prompt used a bare service name and a status. The pinned contract expects kind/name and a constrained cause. A listing-only proxy gets 0/24 component hits. Formatting the same guesses recovers eight component hits but zero joint hits. These proxies are separate from the historical [two-case failures](P05-summary.md).

The new policy uses the pinned upstream tool registry. It proposes app, namespace and node targets. It links replica deficits to quota and controller events, NotReady to unit state, probe failures to declared ports, Secret references to inventory and configuration, endpoint defects to connectivity, and startup failures to logs. Missing ConfigMaps have no direct class in this vocabulary and cause abstention when identified. The typed six-read screen achieves component recall 18/20/21 and joint recall 7/9/10 at ranks 1/3/5 respectively, each out of 24. The final policy achieves 23/23/23 and 22/22/22.

The investigation branches on available evidence. The graph arms rank ambiguous services using direct callers, transposed edges, total degree or extra weight for nonreciprocal incoming edges. These weights are heuristics. The combined policy checks routing and local mechanisms before falling back to relative latency. Route checks compare a failing path with a gateway destination. Latency ranking takes the maximum observed current-to-normal ratio with a 1 ms denominator floor. It can confuse a downstream slowdown with its source.

|Development policy|Joint hits|Answered|Wrong|Official closures|Scored steps|
|---|---:|---:|---:|---:|---:|
|Typed screen|7|23|16|1|167|
|Adaptive fixed|18|24|6|15|267|
|Forward / weighted, each|19|24|5|15|280|
|Reversed / bidirectional, each|18|24|6|15|280|
|Fixed plus Qwen rerank|18|24|6|15|267|
|Routing without relative latency|19|24|5|16|267|
|Relative latency without routing|21|24|3|17|268|
|Combined ranking|22|24|2|18|267|
|Combined with evidence gate|17|17|0|15|260|
|Combined plus Qwen rerank|22|24|2|18|267|
|Upstream ReAct|0|22|22|0|94|

Both one-component ablations include the service-account check. Compared with fixed, combined ranking gained four and lost zero. Compared with the strongest graph baseline it gained 12.5 percentage points. Compared with the strongest ablation it gained 4.17 points. Paired exploratory percentile intervals for these three comparisons are [0, 38.46], [0, 26.92] and [0, 12.50] points. Resample eight whole category groups with replacement 10,000 times, seed 1707. These intervals ignore selection during development. Neither the 10-point objective against the strongest alternative nor statistical superiority is established. Combined ranking got 15/16 Boutique and 7/8 TrainTicket. One case per workload remains wrong.

## Evidence risk and counterfactuals

Distinct facets of the same hypothesis are combined as a set. Repetition cannot supply a second facet. Multiple incompatible findings block gated submission. A status and correlated symptoms can still be misleading. A configuration plus an event is complementary evidence, with no assumed statistical independence. A 403 plus an unbound account, for example, cannot exclude registry policy problems.

Seven combined answers failed the internal gate, including five correct answers. Requiring support yields 70.83% coverage, 100% conditional accuracy and 70.83% all-case JRA. Two accepted answers still lack official closure. Ungated JRA is 91.67% and ECR 75%. Preserve both policies for research only. The ungated arm never feeds remediation.

Masking alerts, application YAML, resource descriptions or error logs separately gives 16, 20, 15 and 19 joint hits. Alert masking causes eight abstentions. These are missing-input stress tests on the same snapshots. Official milestone scoring may still credit tool calls under masking. Use JRA for these contrasts. Only three incidents had informative edges among ambiguous queried candidates. Direction weighting offered no gain over forward order. Leave graph reads out of the combined arm.

## Local model and cost audit

[All 20 arms and resource counters](../../../research/p07a-development.csv). Qwen3-0.6B Q8_0, verified llama.cpp and tokenizer, CPU only, two threads, seed 17, temperature zero, context 6144, generation cap 192 and 150 s per invocation. Both model paths use the same local runner and upstream registered tools. The bounded reranker sees only filtered indicators and up to five candidate pairs when an unsupported choice has alternatives. It has no execution or evidence-approval authority. Five calls on fixed and four on combined changed neither score. Combined took 45 ms summed over 24 warm decisions, versus 12.57 s with reranking. Keep the model out of the default research policy.

The pinned skill-free ReAct harness used the same generic incident question within each namespace. Every case made three identical dependency queries. All 22 submissions guessed a missing service account without any observation of account state. Two TrainTicket cases exhausted 20 steps after three reads, eight timeouts and nine over-context rejections each. Keep both in all-case accuracy. There were 94 officially scored actions plus 34 invalid steps. ReAct component hits 2, fault hits 0, joint hits 0, ECR 0, coverage 91.67%, conditional accuracy 0. All 22 answers lacked even two distinct reads. Internal support is a policy diagnostic separate from official ECR.

Exact full prompt memoization reused 86 of 94 successful generations. Eight physical successful calls used 34,714 input and 618 output tokens. The CSV counts logical successful tokens including cached completions, excluding incomplete generation. Timeouts lack final token counts. ReAct measured 3363.90 s including failures, with 1,456,340,992 bytes sampled peak model RSS and 6667.84 sampled child CPU seconds. Cached median latency is unsuitable for cold inference estimates. Logical generation seconds sum measured successful latencies including reuse. Some development scoring overlapped inference on this host. Model startup integrity checks, registry setup and scoring are outside decision times. Resource timing is descriptive. The prompt cache and tight memory budget limit conclusions about other runtimes.

Local raw SHA256 in run order

```text
deterministic 36b7f751c3740eb046438e2978efe1a7601c00a8162f0ca83b3a4be041b4a455
fixed-assist  6e4a5e045b90ee7a223b2bfe1e834d8aacda30fd5725efd92e7b0bb2e1e0ddb0
react         d07d311334ff8ca463d9054a62411ef2c217afeb2d651da5ac5aa6e8f8082e06
hybrid-assist 0900c06857cfa63105a482e78f0d713f71cf0bdb777930a68b363ffb5e8501b6
```

The hashes identify local evidence containing timings. Do not expect bit-identical timestamps or deadline outcomes. ReAct and fixed assistance started while the deterministic policy was being extended. Fixed-assist tool histories matched the final fixed histories in all 24 cases. Fixed assistance was rescored after correcting performance-category handling. Local cumulative suite on disposable PostgreSQL passed 104 tests in 25.91 s with 100% domain coverage. No production module or permission changed.

## Reproduction

From repository root with the locked Windows Python 3.12 environment, PYTHONPATH=src and verified P02 local model and llama.cpp assets, run these commands in order. Keep raw JSONL files local.

```text
python scripts/prepare_p07a.py
python scripts/prepare_p07a.py --evaluator
python scripts/p07a.py legacy format typed fixed forward reverse both weighted gate-fixed routing relative hybrid gate-hybrid no-alerts no-config no-detail no-logs
python scripts/p07a_models.py
python scripts/p07a_models.py --hybrid-assist
python scripts/p07a_report.py DET_JSONL ASSIST_JSONL REACT_JSONL HYBRID_ASSIST_JSONL
```

Use the four emitted paths for the last command. Every run creates new artifacts. The two preparation modes verify separate cache and annotation digests at revision a38ef39616e1d1dfaa497948eb140ce5d58223cc. The isolated scorer checks the exact split, evaluator pins and official disk versus in-memory metrics. Only metrics leave the evaluator. Rank-k diagnostics use the official top-one primitive on each prefix member, including proposals withheld by the gate. Only the first submitted prediction determines official JRA. ReAct has its own submission parser. The deterministic adapter can return fewer than three alternatives. All methods have at most 20 interactions including submission. The setup exposes namespace and the same tool registry without category, label, golden paths or case-specific symptom. Only tool caches were staged. Separate source trees for GetSourceCode were unavailable. This is a reduced replay setting.

Retain the initial temporary-directory denial, duplicate YAML read (now memoized), incorrect performance alert credit (now gated by the original category inside the scorer) and empty graph due to multiline tree parsing as failed attempts. Earlier fixed ECR of 17 became 15. The initial graph tie at 18 was invalid. The rerun parses direct upstream and first-level downstream edges. Original records remain under ignored artifacts. No new split, model download or paid inference.
