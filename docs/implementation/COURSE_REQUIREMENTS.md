# Provisional engineering scope v1 | 2026-12-26

Owner-authorized and frozen under blueprint 2.1. Zaid Bin Naveed is the sole developer. Official instructor rubric and submission deadline are PENDING. This mapping uses conventional DevOps outcomes. Formal compliance is unverified. The 12–14 week estimate is for planning only.

Git history and verified Actions checks establish change control and CI. Docker Compose supports reproducible backend tests. Kubernetes, Kustomize infrastructure as code and Argo CD provide controlled delivery. Correlated telemetry demonstrates observability. Denial tests establish security boundaries. Recovery and restore drills assess reliability. Locked environments, checksums, cumulative testing and runbook documentation support reproduction.

Unknowns include prescribed platforms, grading weights, mandatory tools, demonstration format and deadlines. When supplied, map each criterion to evidence, identify gaps and record a scope-change ADR. Update affected phases and checklists, preserve accepted contracts and refer conflicts to the owner.

| Work | Evidence |
|---|---|
| P00 governance | Source review, ADRs, CI and diagnostics |
| P01 persistence | Locked setup, migration and restart tests |
| P02 replay | Local model and scorer parity |
| P03 infrastructure | Repeatable cluster, telemetry and actual denials |
| P04 detection | Reset fixtures and held-out metrics |
| P05 investigation | Development ablations and evidence validation |
| P06 recovery | Staging, approvals, receipt verification and isolated compensation tests |
| P07 research | Exposed paired results and [ineligible confirmation decision](../../research/p07-disposition.md) |
| P08 release engineering | Supply chain, restore drill and owner approval |
| P09 demonstration scope | CLI, API and existing research visuals under [ADR 0008](../adr/0008-release-scope.md). Reassess frontend only against an explicit rubric requirement and owner approval. |
| P10 assessment | [Release ledger, reproduction, recording and report](../delivery/release.md) |
