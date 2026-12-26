# ADR 2 | Privilege boundaries and GitOps recovery

Treat model output, user input and telemetry as hostile. Keep replay disconnected from clusters and answer keys. Bound read templates, time windows and response sizes. Reject fabricated observations and test injection, secret redaction and budget exhaustion. The model receives no shell, tokens, database access or network egress.

Separate API, namespaced reader, deterministic broker, executor, independent read-only verifier and temporary injector. Use Restricted pods and enforced default-deny networking. Prove denial through real cross-namespace, Secrets and network requests. Test audit update denial. A database administrator remains a trust dependency.

Allow only a proposed revert to verified Git state. Validate an exact diff in isolated staging with admission and functional tests. Bind single-use manual approval to digest, UID, revision, policy, expiry and verifier. Under target lock recheck authorization and emergency stop before protected merge and Argo sync. Test replay, concurrent claims, stale revisions and changed targets.

Freeze uncertain writes and reconcile before any retry. Verify synthetic transactions and sustained service levels independently. Record rollback as a separately authorized operation and escalate on uncertainty. Test failed rollback and emergency revocation. This adds latency to contain cascading failures.
