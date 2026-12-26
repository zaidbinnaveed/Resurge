# P04 | Gateway detection

Base d5818f82b2eaf2ccd1f10b6f70ed0028e52f5e15. P03 ledger [bootstrap](https://github.com/zaidbinnaveed/Resurge/actions/runs/51989483925) and [backend](https://github.com/zaidbinnaveed/Resurge/actions/runs/51989483867) passed. See [diagnostics](../diagnostics/P04-summary.md).

Run PYTHONPATH=src uv run --locked python scripts/evaluate_detection.py with Python 3.12. CI also executes bash scripts/check-p01.sh --lab in an isolated environment. No new dependencies, database migration or production endpoint. Revert the branch to disable. Fault controls live in tests and the existing kind operator script. No injection capability in the detector. No automated mitigation.

Gateway v1 uses failure fraction, p95 milliseconds and fraction over 250 ms. For a single probe these are the failure indicator, elapsed time and slow indicator. Fixed limits are 20%, 500 ms or 95% slow. The SLO proxy uses 5% errors or 250 ms. Both score by maximum ratio. The ML score uses fifth-neighbor Euclidean distance in healthy training MAD units with floors of .01, 15 ms and .05. The 99th percentile on clean validation sets the cutoff. Five neighbors reduce sensitivity to one isolated reference. A bounded 400-row reference allows exact search and digest-pinned JSON without native ML dependencies or executable serialization on LOW_MEMORY. No online fitting. Any drift requires fresh evaluation.

All methods require two consecutive scores at least one. Report window precision, recall, F1, stepwise PR area (average precision with tied scores grouped), false alert starts per healthy hour, and time from onset to end of first triggering window. Misses excluded from mean delay and counted separately. Reset state between runs. Synthetic windows and live smoke samples have different cadence. No generalization claim to production or reserved P07 cases.

Await verified publication and owner review before acceptance.
