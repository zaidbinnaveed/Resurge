# P06 | Disposable lab only

Base 7d22074bf1daba297d350e74a746dd53cc8c1cd8 verified with ledger blob ed3cac76a3eac42eab759103964fd1f7836d6c7f and runs 51995716342 and 51995716316. Owner explicitly preauthorized the payment selector fault in disposable Actions kind, same-revision Argo reconciliation, forced verifier failure with escalation and isolated rollback tests. No general operator authority, production mutation, model proposal or BEDI-triggered action.

Use bash scripts/check-p01.sh --lab in the existing disposable workflow. Three recovery trials and one negative control. A healthy receipt baseline, authorized operator drift to absent, empty endpoints and three 503s establish the scenario. No correction to Git desired state is needed. Only a selective sync of the pinned payment Service is admissible. Never restore the broken selector on verifier failure. Freeze and escalate. No automatic retries.

P07 freeze remains blocked by development research requirements. Frontend remains gated.
