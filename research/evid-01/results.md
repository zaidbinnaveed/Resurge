# EVID-01 | Independent health and mechanism verification | 2026-12-30

**Stop. The prespecified reliability and efficiency claim failed.** BEDI submitted 95 correct answers on 132 cases. A direct rule with identical access and routing submitted 101 correct answers at exactly the same read cost. BEDI avoided one false alarm, but did so by returning unknown. No candidate freeze, model promotion or additional training is justified.

[Protocol and implementation](https://github.com/zaidbinnaveed/Resurge/commit/9b2fe7a9861f81b07904ae2f42eb43613277495e) followed LEARN-06 at ccf5121. [Six acquisition jobs](https://github.com/zaidbinnaveed/Resurge/actions/runs/52721240874) supplied [sealed observations](https://github.com/zaidbinnaveed/Resurge/commit/aacd6602f568403fdce815a3cc67a5a6e1a0f71f). All validation cases are retired. See [protocol](plan.md), [metrics and matrices](metrics.json), [all arms](ablations.csv), [decision traces](traces.json.gz), [diagnostics](diagnostics.md) and [replay](reproduction.md).

## Decision against locked objectives

|Measure|BEDI|Enhanced direct|Decision|
|---|---:|---:|---|
|All-case joint accuracy|95/132 (71.97%)|101/132 (76.52%)|One fewer hit in each job. Meets numerical -5 point margin, fails superiority|
|Submission coverage|95/132 (71.97%)|101/132 (76.52%)|Below 75%, short four submissions|
|Incorrect submissions|0/95|0/101|Observed risk gate met|
|Positive healthy hits|35/42|35/42|Both above 75%|
|False alarms|0/42|1/42|Within 5%|
|False healthy|0/90|0/90|Within 2%|
|Replay group calls|703|792|89 fewer (11.24%), but adaptive direct also used 703|

The observed paired shift was -4.55 points. Every deployment yielded -1/22, so both order statistics of the planned median interval are -4.55 points. The nominal 96.875% construction depends on independent jobs with a common median. Repeated cells, only two application implementations, common instrumentation and unverified physical hosts make the degenerate interval uninformative about new applications. No general noninferiority, equivalence or zero-risk claim follows. Read differences were -15 in five jobs and -14 in one. All primary requirements had to pass. No post hoc threshold adjustments.

## Where information helped

|Arm|HTTP /66|Queue /66|Joint /132|Common /102|Fault joint supported /90|False healthy /90|False alarm /42|Unknown /132|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Historical direct|36|36|72|72|48|30|12|6|
|LEARN-05 weak-rule|36|36|72|72|48|30|12|6|
|LEARN-06 corroboration|42|42|84|84|54|12|12|6|
|Frozen LEARN-06 hybrid|42|42|84|84|54|12|12|6|
|Function alone|18|18|36|30|0|0|0|12|
|Enhanced direct|51|50|101|89|66|0|1|12|
|Adaptive direct|51|50|101|89|66|0|1|12|
|Statistical ratio|51|50|101|89|66|0|1|12|
|Graph priority|51|50|101|89|66|0|1|12|
|BEDI|48|47|95|83|60|0|0|13|

The historical interface cannot consume every new probe. The common subset excludes six quiet cases without client counters, twelve process exits and twelve open-set cases. It restricts the label space but still gives modern policies their additional sensors. Historical arms share their original interface with one another. The full-source comparison isolates policy differences. Improvements over history alone cannot establish algorithmic superiority. The statistical method is a simple baseline-relative anomaly rule. No learned weights were fit. The learning superiority hypothesis remains unsupported.

The evaluator checklist counts correct fault answers with observable mechanism witnesses. It uses the collected record, including probes a method may not have requested, so it measures available support rather than independent human adjudication or official ECR. Of 90 faulty cases BEDI identified the correct component in 60, the correct mechanism in 60 and both in 60. Enhanced direct got 66 on each. BEDI's raw first-candidate score including health was 95, versus 95 for enhanced direct, which gained six through eligibility filtering. Candidate ties use the locked tuple order. The raw metric falls back to the decision when no mechanism is ranked.

## Health and uncertainty

|Truth|HEALTHY|FAULTY|UNKNOWN|
|---|---:|---:|---:|
|Healthy|35|0|7|
|Faulty|0|84|6|

BEDI established a state on 119/132 (90.15%). It identified a cause on 60/90 faulty cases (66.67%). Of 84 confirmed faults, 24 remained unresolved. Those were six each of missing rejection counters, missing dependency timing, absent process status and novel wrong results. Missing correctness produced six unknown healthy and six unknown faulty outcomes. All stayed in the denominator. Functional checks alone established a state on 120 cases but supplied no cause. Counting health decisions as mechanism answers would overstate utility.

All 95 BEDI submissions were correct, as were the 101 enhanced submissions. At 66 matched submissions both had zero observed risk. At 99 only enhanced of these two could submit enough, with zero observed errors. Neither reached 119. Rule-only historical risk at 66 was 33.33% under fractional ties. No probabilities, calibration fit, ECE or Brier score apply. The direct false alarm was a state judgment without a submitted mechanism. Read the two error measures together.

## Failure analysis and ablations

|Change from BEDI|Joint hits|Calls|Interpretation on this fixture|
|---|---:|---:|---|
|Remove liveness|89|726|Six fewer identified process exits. Missing liveness also triggers investigation|
|Remove transactions|95|528|Twelve false healthy despite unchanged joint total|
|Remove mechanism ranking|35|594|Only healthy decisions earn credit|
|Remove consistency checks|89|703|Six false alarms and 12/18 conflict hits instead of 18/18|
|Ignore staleness and ordering|95|714|Eleven extra calls, no accuracy gain|
|Remove verified edges|89|703|Six fewer hits. Local counters remain available|
|Read everything|95|792|Exactly the same health and diagnosis outcomes|
|Force an answer|101|703|31/132 incorrect submissions, seven false alarms|

These interventions change downstream routing and sometimes available hypotheses. They do not identify independent causal effects. Enhanced direct also resolved all 18 predefined conflicts. Simple duplicated status was often inconsistent with a failed task despite a running process. The second challenge reused the application and could share its defects. Neither independent corroboration nor graph reasoning guarantees correctness.

**Every loss to enhanced direct was a late-gap case.** The peer probe exceeded 40 ms and both client and witness exceeded 60 ms. The rule accepted peer delay. BEDI also demanded an application peer median, unavailable by design. A second missing source vetoed a plausible cause despite independently observed delay. In job 5 the direct peer took 85.383 ms, load p95 was 86.829 ms and readback took 86.860 ms. This is evidence of excessive rigidity. A future study could test substitution of a verified direct peer measurement for an unavailable timer under competing local delays. It would need fresh codebases and independently varied upstream and local delays. Do not tune this cohort.

Job 5's nominally healthy stale-warning case recorded 86.182 ms p95 against the 60 ms bound but 0.938 ms functional latency, correct results and zero request failures. This was the sole nominal healthy load breach. Enhanced direct marked faulty. BEDI returned unknown. Neither established normal operation. The false-alarm difference therefore depends on the nominal truth convention.

Three strictly later correct and timely checks passed in 6/6 planned returns to the baseline peer, 0/6 continued slow paths and 0/6 unrelated writes. This is a controlled route change, not spontaneous healing, a repair of the original delayed peer or evidence of a unique cause. No independent spontaneous event was observed. No remediation privileges were exercised by inference.

## Cost and scope

[First pass](cost.json) and [verification pass](repeat-cost.json) include local group decoding, hashing, evidence checks and decisions. BEDI read 104,841 bytes versus 113,114 fixed direct and 104,841 adaptive direct. First median/p95 in ms were 1.085/1.605, 1.116/1.622 and 1.089/1.602 respectively. Repeat medians were 1.128, 1.179 and 1.133. Both fixed versions made 89 additional requests with no change in state or answer compared with their respective adaptive versions. This is an observed redundancy comparison, not an oracle for every unnecessary call. Legacy zero call fields mean uninstrumented counter-array replay. Functional-only used 132 group reads. Collection always ran all probes. These savings cannot be projected onto production latency.

This validation tested new application code on fresh hosted Linux jobs outside development. It does not provide independent third-party adjudication, a new incident source, OS transfer, production traffic or independent physical infrastructure. The two paths ran sequentially. Configuration, codebase and storage are partially confounded. A verified local endpoint edge and ordering of bounded windows do not reconstruct a distributed causal chain. The plateau remains unresolved. Stop here for owner review.
