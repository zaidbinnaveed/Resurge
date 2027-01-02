# REP-02 | Partial readiness

[Commit 5e37e28d962fe70c71496bfe647a32085e10d60f](https://github.com/zaidbinnaveed/Resurge/commit/5e37e28d962fe70c71496bfe647a32085e10d60f) · [backend evidence](https://github.com/zaidbinnaveed/Resurge/actions/runs/52151224257/job/161262369528) · [aggregate counters and hashes](evidence.txt)

The reference expands a Running pod only when zero containers are ready. A second container can mask a failing probe. Compare testing unequal ready and total counts, REP-01 ordering, both and a direct warning rule. Each blocked update has a healthy replica and a second healthy application drawn from the preceding healthy snapshot. First-warning capture can include transient startup failures. Per-case events were not retained. The cause of the warning distribution is unresolved.

|Natural order|Joint / 6|Answers|Accepted hits / accepted|Reads|Brier|
|---|---:|---:|---:|---:|---:|
|Reference|2|6|0/0|48|.222|
|Ordering|2|6|0/0|48|.222|
|Partial readiness|2|6|1/1|53|.167|
|Both|2|6|2/2|58|.111|
|Direct warnings|2|6|n/a|12|n/a|

The two changes together recovered supported hits but no additional ungated hits. Reversing position moved partial-only accepted hits between zero and two. Both changes held at two. Masking warnings left two ungated hits and zero accepted hits. The screen already guesses wrong port for an unready pod. A score can survive evidence removal. No healthy control was answered. Do not promote this expensive procedure on accuracy grounds. Compare against direct rules again with a startup check and observe only sanitized event categories.

For every arm with a gate, apply the REP-01 probabilities 2/3 when supported and 1/3 otherwise, without refitting. Brier is mean squared error over the six proposals. No independent probability guarantee. Only three mechanisms, each repeated under two configurations. Wrong path has no exact class. Six blocked updates are the denominator. No official ECR. Replay as REP-01 at the linked revision with RUN_REP02=1. Ubuntu 108 tests in 14.34 s, Windows 108 in 44.83 s. The namespace was deleted, denial controls held and the dependency audit passed.
