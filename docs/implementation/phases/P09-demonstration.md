# P09 | When should an incident stay open?

Run `python -I scripts/demo.py` from the repository root with Python 3.12. The [archived console output](../diagnostics/P09-demo.txt) comes from the [P09 demonstration job](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340534341/job/165191764324). It runs offline with no package installation, credentials or cluster. The revision identifies that specific measurement. For a fresh demonstration use the backend Actions summary for the current revision.

## Five-minute walkthrough

|Time|Show|Explain|
|---|---|---|
|0:00–0:45|CLI and API section|An operator creates an incident, queues a diagnostic run and reads state, evidence and audit history. An anonymous read fails with 401. An authenticated auditor can read but cannot cancel (403). This is a separate replay fixture.|
|0:45–1:45|Observation section|Trace gateway → checkout → payment. A lab-only service selector disruption removes the payment endpoints. Three consecutive HTTP 503 responses produce two alerts. The same incident key collapses both alerts into one incident per trial.|
|1:45–2:30|Diagnosis|Two gateway references support the symptom. BEDI reports missing_mechanism. The diagnostic incident escalates without claiming a cause. The operator knows the injected fault from the lab setup. That knowledge is outside the diagnostic reader.|
|2:30–3:45|Recovery rows 1–3|A separately authorized broker checks a specific selector correction. Admission rejects a substituted revision. Argo CD reconciles the approved revision. A fresh functional window and matching identity and configuration support recovery. Observation and total intervals both start at injection.|
|3:45–4:30|Row 4 and emergency stop|The service answers successfully again. The intentional rejection policy withholds closure anyway. This is a negative verification control, not a failed physical restore. Role revocation and the stop flag prevent redispatch.|
|4:30–5:00|[Development comparison](../../../research/consolidation.md#cloud-opsbench-development-replay) and [closure](../../../research/p07-disposition.md)|The existing research table covers exposed cases only. No independent generalization result exists. Recovery outcomes cannot establish diagnosis accuracy.|

## Live evidence

The [backend job](../../../.github/workflows/backend.yml) runs the existing disposable lab under the [P08 runbook](P08-validation.md). It exercises the real CLI and v1 API, PostgreSQL, a one-node kind cluster, telemetry, admission, Argo CD and independent verification. The presentation step has no cluster client and sends no requests. It checks the ordered stdout from that run, binds the expected Git revision and proposal digests, checks all four outcomes and emits only bounded measurements and fixed explanatory text. The workflow removes the temporary log and publishes the walkthrough to the Actions summary after the security checks. Never publish raw logs as demo inputs.

To rebuild a summary inside the authorized disposable runner from the original untimestamped stdout, run `python3 -I scripts/demo.py --log "$log" --revision "$LAB_REVISION"` before cleanup. The parser validates expected events, not the authenticity of arbitrary supplied text. Check the job identity, result and revision. For a failed job retain the failure record and withhold acceptance. Do not substitute the offline transcript for a failed live run.

## Scope

The owner accepted the existing eleven high package matches only for this isolated educational environment under the [documented mitigations](../diagnostics/P08-acceptance.md). Keep database access on loopback, retain the disposable namespace and network controls, use short-lived identities and never attach production credentials. No optional frontend, benchmark acquisition, training or production deployment is included. Final release packaging and a recorded demonstration belong to P10.
