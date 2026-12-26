# P01 | In progress

Codex, 2026-12-26. Base 8ff9c244a419cc6de5f5bde7e8d2be3418f65d11, verified [ledger CI](https://github.com/zaidbinnaveed/Resurge/actions/runs/51933154282) after the 37-check P00 baseline. Local branch phase/p01-backend-foundation.

Implement development-only replay. The operator submits a bounded fingerprint and severity, queues one job and can cancel before completion. A one-shot worker records synthetic evidence and a diagnosis. The auditor can read state, evidence and audit. No model, executor, cluster, UI or benchmark. See [diagnostics](../diagnostics/P01-summary.md).

Acceptance requires the README check, clean setup, migrations, recovery and restore, API contract and security tests, then exact branch and main CI verification. Container execution and publication pending. Do not advance.
