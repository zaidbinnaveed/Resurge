# P00 bootstrap | LOCAL_VALIDATED

Codex, 2026-12-26. See [environment](../diagnostics/P00-summary.md). Initial folder held only the blueprint. Git status initially failed outside a repository. No prior SHA, tests, services or cumulative integrations. Canonical ref listing succeeded empty. Initialized main and fetched origin.

Scope covers repository hygiene, CI, course mapping, security, ADRs and evaluation design. No application, dependency lock, typed package, migration, model run or research result applies yet. See [handoff](../HANDOFF.md). Provisional scope v1 frozen. Owner confirmed repository author. Publication evidence follows in the ledger after CI.

## Local evidence

On 2026-12-26 UTC, bash scripts/verify.sh initially exited 1 at 10:09:42 after 26 passes and one failure in one second. The supplied blueprint changed from 2.0 to 2.1 during bootstrap. Compared revisions and pinned the new original bytes. Preserve Markdown hard breaks in the supplied document. The document integrity regression passed in the 30-check rerun at 10:10:42.

Expanded suite on tree d8f5972ef09a9e9d2b90c9d69903b15f1872d08c ran 10:11:13–10:11:14 UTC. Exit 0, 37 passed, zero failures or skips. Includes shell syntax, staged formatting, required documents, ignore probes, pattern-based secret detection and simulated authentication failure, conflicting origin, history and untracked data. Secret patterns cannot detect every credential. Real bash scripts/bootstrap-preflight.sh exited 0 against empty origin. No actual authentication failure induced.

Local artifacts/P00.json and artifacts/P00.log refresh on each run and identify the tested tree. Initial failure retained as artifacts/initial.json and artifacts/initial.log. No previous phases to integrate. Recheck exact tree before committing.
