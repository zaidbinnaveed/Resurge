# Changes

P00 introduces local repository checks, CI configuration and engineering drafts. No application contracts or migrations exist.

P01 introduces v1 replay contracts, migrations 001 and 002, a restricted local client, transactional job leasing, synthetic evidence, tests and a Compose verification workflow.

P02 adds optional operator-driven snapshot jobs and local CPU inference. Migration 003 adds a nullable snapshot selector. Existing synthetic jobs retain their original API and NULL selector. Rollback requires archiving any populated replay database before downgrade. Docker CI retains P00 and P01 tests and adds replay regression cases.
