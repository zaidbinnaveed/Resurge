# Changes

P06 adds a disposable payment drift broker, scoped selective Argo sync, independent verification, emergency stop and isolated rollback tests. No public API or persistent application schema changes. Synthetic BEDI stress tests show sensitivity to propagation assumptions.

P05 adds the BEDI development policy, paired offline runs, evidence checks and a scoped lab audit event. No public API or schema change. Joint accuracy remains zero on the two development cases.

P04 adds bounded nearest-neighbor scoring, grouped evaluation against two conventional rules, isolated reset tests and repeated alert delivery in the disposable lab. No persistent schema or public API change.

P00 introduces local repository checks, CI configuration and engineering drafts. No application contracts or migrations exist.

P01 introduces v1 replay contracts, migrations 001 and 002, a restricted local client, transactional job leasing, synthetic evidence, tests and a Compose verification workflow.

P02 adds optional operator-driven snapshot jobs and local CPU inference. Migration 003 adds a nullable snapshot selector. Existing synthetic jobs retain their original API and NULL selector. Rollback requires archiving any populated replay database before downgrade. Docker CI retains P00 and P01 tests and adds replay regression cases.

P03 adds migration 004, tagged observation jobs, a disposable commerce lab, OpenTelemetry and Prometheus signals, and GitOps reconciliation checks. Existing API and replay contracts remain in force.
