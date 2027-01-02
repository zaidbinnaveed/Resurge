# ADR 0008 | Freeze research scope and finish the release

**Owner-approved scope revision, 2026-12-30.** Effective from research checkpoint [ffe6620](https://github.com/zaidbinnaveed/Resurge/commit/ffe662085b97af4f447ad78fc227c72ce78b3d87). Applies on [draft PR 7](https://github.com/zaidbinnaveed/Resurge/pull/7). This decision supersedes conflicting expansion plans, pause instructions for consolidation and mandatory frontend milestones. The [master blueprint](../../RESURGE_Master_Engineering_Blueprint_2026-2027.md) remains unchanged. Its engineering, security, review, testing and publication gates continue to apply.

## Decision

Finish the existing evidence-driven diagnosis and controlled recovery system. The scientific deliverable is an honest comparison with preserved negative results. A positive result is not a release requirement.

Cancel EVID-02 implementation and acquisition. Preserve its [proposal](../../research/evid-02/proposal.md), [review](../../research/evid-02/feasibility.md) and [unadopted protocol](../../research/evid-02/protocol-candidate.md). End training, fine-tuning and exploratory work. No LEARN-07, EVID-03, external application integration or architectural redesign. Any expansion requires explicit owner authorization.

|Order|Exit condition|
|---|---|
|P07-A consolidation|Publish the [research synthesis](../../research/consolidation.md), exact candidate identity and handoff. Preserve every experiment. Verify branch, CI and owner review status.|
|P07 confirmation|Prepare one Cloud-OpsBench lock with independent eligibility evidence. Obtain explicit owner approval before reserved execution. Publish the unchanged outcome, including a negative one, or document a concrete blocker if a valid run is impossible. No substitution, tuning or second attempt to improve results.|
|P08 backend finalization|After the P07 disposition, verify existing PostgreSQL, ingestion, auth, workers, Kubernetes observation, anomaly detection, investigation, audit, broker and independent verification through the existing CLI or versioned API. Fix demonstrated defects only. Run cumulative integration, resilience, security, performance and reproduction checks.|
|P09 scope reduction|Use CLI, API and existing research visuals for demonstration. No optional frontend. Reassess only if the actual instructor rubric explicitly requires it, with owner approval.|
|P10 release|Publish installation and execution instructions, README, architecture diagrams, methodology, results or documented gaps, register, security, verification, limitations, reproducibility, course mapping, technical report and concise recorded demonstration. Verify a clean install and end-to-end run from the exact published release candidate before final acceptance.|

Push each completed phase to the canonical repository and verify the remote revision and required CI. Keep draft and merge gates intact. This scope decision grants no benchmark, merge, model promotion, live recovery, role change or release authorization. Keep [diagnosis](0006-bedi.md) separate from the [broker](0007-lab-broker.md). Only explicitly authorized disposable lab scenarios may demonstrate controlled recovery.
