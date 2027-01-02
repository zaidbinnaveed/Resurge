# REP-04 | Match each mechanism to its readiness event

[Commit e0c1656d94f7301ffa280f2f28d73ea4ecbc5ae1](https://github.com/zaidbinnaveed/Resurge/commit/e0c1656d94f7301ffa280f2f28d73ea4ecbc5ae1) · [backend job](https://github.com/zaidbinnaveed/Resurge/actions/runs/52154180515/job/161271889480) · [sanitized evidence and checksums](evidence.txt)

Six fresh kind deployments replicated the port, protocol and path faults from REP-03. Each has a sidecar and is paired with a healthy service. Scores use the injected application and mechanism. Each mechanism occurs twice. The path fault has no exact output class, so the all-case maximum is 4/6. These are paired engineering controls on familiar mechanisms, with no independent estimate of broader superiority. No official ECR or Cloud-OpsBench JRA was computed here.

## Ablation

For warning set W, first restrict to individual lines containing the readiness failure marker. Within each line, map connection refusal to a candidate port mismatch. Map a server-gave-HTTP warning, or an HTTPS request with an explicit TLS first-record or wrong-version error, to a protocol mismatch. Take the union of candidates. Return one only if the union is a singleton. The optional check compares that hypothesis to declared ports and probe scheme. The proposal is still fallible. A refused connection can reflect process failure and a TLS version error can reflect incompatible peers.

|Method|Correct / 6|Wrong|Abstained|Internal gate hits / accepted|Logical reads|Late replay ms total|
|---|---:|---:|---:|---:|---:|---:|
|REP-02 full|2|4|0|2/2|58|1.201|
|Original direct|2|4|0|n/a|12|0.080|
|REP-03 bounded|2|4|0|2/2|18|49.712|
|Same-event only|2|0|4|n/a|12|0.076|
|TLS only|2|4|0|n/a|12|0.077|
|Both changes|4|0|2|n/a|12|0.075|
|Both plus configuration|4|0|2|4/4|16|33.141|

The first three rows report proposals before any gate. Gating REP-02 full or REP-03 bounded produces two submissions and four abstentions. With both changes and the configuration check, coverage is 66.7%, conditional accuracy 100%, and wrong/all is zero. No claim of 70% coverage. The four answered cases give conditional Brier 1/9 under the REP-01 2/3 reliability estimate, with only one supporting calibration example. This is insufficient for calibrated deployment. The ungated combination has no independent corroboration requirement.

All six histories contained refusal text. Two also contained handshake failures, two contained 404s. Global refusal matching hid protocol evidence. The paired ablation supports the interaction hypothesis. Early and late gated counts agree. All healthy and warning-masked controls elicited zero gated answers. Six deployments are the denominator, not twelve. The two additional hits versus the original direct rule come from one fault family. The two-sided exact sign test on just two discordant pairs gives p=.5 even assuming independence.

Retain scoped extraction and explicit protocol evidence in the offline specialist. Omit YAML parsing from its ranking path. Keep the corroboration comparison for research. No remediation use. Stop tuning this family. A stronger independent test needs unfamiliar services, healthy-but-slow processes, certificate failures, conflicting histories, multiple unready pods and unseen mechanisms with prespecified alternatives. The original 22/24 formulation is unchanged as a reference. The specialist is not a replacement for general BEDI.

## Replay and checks

Use REP-01's disposable runner instructions with this revision and RUN_REP04=1. The experiment trigger is opt-in outside the measurement commit. Use the checked-in plan and deny-all namespace fixture. A temporary scoped identity creates deployments, then the namespace is deleted before the offline comparison. No model, runtime broker credentials or reserved labels are needed. Evidence hashes identify ephemeral inputs. Rebuilding yields different cluster IDs and timing. CPU wall times exclude capture and include YAML parsing when used, so do not infer live network latency. The evidence records zero counts as absent keys.

Windows 110 tests in 33.44 s, Linux 110 in 14.75 s. Kubernetes authorization denials, cleanup and 45-package audit passed. For a local regression check use python scripts/p07a_regression.py followed by the original deterministic JSONL path. It verifies the raw digest and replays each expected call before comparing top-five predictions and gate state. Both adapters matched all 24 sealed traces without scoring labels.
