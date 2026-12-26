# RESURGE

A research project on evidence-driven Kubernetes diagnosis and independently verified recovery in a disposable lab. P00 contains engineering decisions and repository checks only.

Read the [blueprint](RESURGE_Master_Engineering_Blueprint_2026-2027.md), [ledger](docs/implementation/PHASE_STATUS.md), [decisions](docs/adr/0001-foundation.md) and [evaluation draft](docs/benchmark-protocol.md).

From the repository root in Git Bash or Linux Bash 5 with Git and GNU core utilities, run the following after reviewing and staging intended changes.

```bash
git status --short --branch
bash scripts/verify.sh
```

The check compares the working tree to the index, validates repository hygiene and writes local evidence under artifacts/. Failure returns nonzero. Inspect the named check, fix the cause, stage reviewed files and rerun. No services start or require cleanup. Keep raw reports private.

## CI policy

Require bootstrap on each pull request and main push. Review workflow changes independently. Hosted checks use a read-only token without persistent credentials or deployment access. Retain this suite as new suites arrive. Verify exact main SHA and green checks before advancement. Branch rule configuration remains unverified.
