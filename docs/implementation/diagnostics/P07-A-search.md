# P07-A | Sequential reads on the accepted simulator

Exploratory follow-up to the [audit](../phases/P07-A.md). Each row includes 1600 cases. Seed 602 has expected propagation, 603 regenerates symptoms with reversed propagation, and 602T transposes only the supplied edges. Labels are used for scoring only. No LLM, broker or benchmark scoring. These are operation counts, without system profiling. Synthetic channel agreement does not establish independent evidence.

## Reject unconfirmed fallback

Hypothesis 1. A second node might be more useful than a second channel. At two unit reads compare confirming the first graph choice, reading two first channels and submitting the sole positive, or switching to the second node only if the first signal is absent or clear. The latter two allow unsupported predictions for offline scoring only.

|Seed|Arm|Correct|Wrong|Abstain|Single positive submissions|
|---|---|---:|---:|---:|---:|
|602|Strict|341|8|1251|0|
|602|Split|671|244|685|915|
|602|Switch|654|135|811|440|
|603|Strict|233|8|1359|0|
|603|Split|519|324|757|843|
|603|Switch|517|169|914|445|

Switching added 313 correct and 127 wrong on 602. On 603 it added 284 correct and 161 wrong. A single positive is too unreliable for this policy.

## Keep early rejection for further testing

Hypothesis 2, formulated after the two-read result. When the first channel is clear or missing, a second channel cannot satisfy the exact agreement gate. Save the read for another node. All arms receive four unit reads and stop at first agreement. No partial final attempt when only one read remains. Compare lexical order versus the existing graph gain ranking, with and without this early rejection. This changes the synthetic experiment only. The benchmark remains at 20 interactions.

|Seed|Order|Early rejection|Correct|Wrong|Abstain|Reads|
|---|---|---|---:|---:|---:|---:|
|602|Fixed|No|512|20|1068|5942|
|602|Fixed|Yes|624|21|955|4677|
|602|Graph|No|645|20|935|5702|
|602|Graph|Yes|744|20|836|4519|
|603|Fixed|No|672|17|911|5808|
|603|Fixed|Yes|740|18|842|4582|
|603|Graph|No|510|20|1070|5918|
|603|Graph|Yes|621|20|959|4660|
|602T|Fixed|No|512|20|1068|5942|
|602T|Fixed|Yes|624|21|955|4677|
|602T|Graph|No|506|19|1075|5910|
|602T|Graph|Yes|622|20|958|4661|

With graph order on 602, early rejection raised joint hits from 40.31% to 46.50%, coverage from 41.56% to 47.75%, conditional accuracy from 96.99% to 97.38% and saved 1183 reads. On 603 it gained 6.94 points against the nonadaptive graph but trailed adaptive fixed order by 7.44 points. Under 602T it trails adaptive fixed by two cases. No stable graph advantage or 70% coverage. Fixed order is sensitive to lexical position. Test randomized renaming and independently measured edge reliability before adopting an ordering. The saving depends on a hard gate. With complementary telemetry a missing first channel need not make a second read useless.

## Replay from repository root with Python 3.12

```python
import sys
from collections import Counter
sys.path[:0] = ["src", "scripts"]
from bedi_development import FAMILIES, generate, decide
from resurge.bedi import Action, choose

for seed in (602, 603):
    counts = Counter()
    for view, label in generate(seed, 1600, seed == 603):
        actions = [Action(n, 2, .85) for n in view.candidates]
        first = choose(view.graph, actions, set(), 2).node
        second = choose(view.graph, actions, {first}, 2).node
        x = view.channels[first][0]
        y = view.channels[second][0]
        strict = decide(view, "graph")
        split = None
        if (x in FAMILIES) != (y in FAMILIES):
            split = (first, x) if x in FAMILIES else (second, y)
        adaptive = strict if x in FAMILIES else split
        for arm, pred in [("strict", strict), ("split", split), ("adaptive", adaptive)]:
            counts[arm, "skip" if pred is None else "hit" if pred == label else "miss"] += 1
            counts[arm, "single"] += pred is not None and arm != "strict" and (
                arm == "split" or x not in FAMILIES)
    print(seed, counts)
```

```python
import sys
from dataclasses import replace
from collections import Counter
sys.path[:0] = ["src", "scripts"]
from bedi_development import FAMILIES, generate
from resurge.bedi import Action, choose

for seed, flip in ((602, False), (603, False), (602, True)):
    for arm in ("fixed", "graph", "adaptive", "adaptive-fixed"):
        counts = Counter()
        for view, label in generate(seed, 1600, seed == 603):
            if flip:
                edges = tuple((b, a) for a, b in view.graph.edges)
                view = replace(view, graph=replace(view.graph, edges=edges))
            actions = [Action(n, 1, .85) for n in view.candidates]
            seen = set()
            reads = 0
            pred = None
            while reads <= 2 and len(seen) < len(actions):
                node = (min(set(view.candidates) - seen) if arm.endswith("fixed")
                        else choose(view.graph, actions, seen, 4 - reads).node)
                seen.add(node)
                reads += 1
                x = view.channels[node][0]
                if arm.startswith("adaptive") and x not in FAMILIES:
                    continue
                reads += 1
                if x == view.channels[node][1] and x in FAMILIES:
                    pred = (node, x)
                    break
            counts["reads"] += reads
            counts["skip" if pred is None else "hit" if pred == label else "miss"] += 1
        print(seed, flip, arm, counts)
```
