# P03 Kubernetes observation lab

Codex, 2026-12-26. Base a9761c7c9f4b376c79abb0e8aac2a3d493250974 after P02. [Ledger bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51954518139) and [ledger backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51954518049) succeeded. Prior regression on the same executable source passed 37 bootstrap checks, 25 tests, CLI and CPU replay. No change to published P02 measurements.

See [ADR 5](../../adr/0005-lab.md) and [diagnostics](../diagnostics/P03-summary.md). Scope covers synthetic transactions, infrastructure, credential separation, telemetry collection and observation jobs. No frontend, real payments, automated remediation or external cluster. HTTP v1 remains compatible. Upgrade the disposable DB to 004. Downgrade requires a database without observe-v1 rows.

Require local regression, real hosted kind transactions and enforcement checks, PR review, authorized merge and exact main verification. A policy object or static manifest pass alone cannot establish isolation.
