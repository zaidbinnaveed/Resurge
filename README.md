# Resurge

**Kubernetes incident investigation and verified recovery in a disposable lab**

A payment request fails. The gateway records a 503, but the trace alone cannot tell an operator which change to make. Resurge asks when to open an incident, whether the evidence supports a diagnosis, and whether an authorized correction actually restored service.

[Technical report (PDF)](docs/delivery/Resurge.pdf) · [Run the lab](docs/delivery/operations.md) · [Demonstration](docs/implementation/phases/P09-demonstration.md) · [Research record](research/consolidation.md) · [Release evidence](docs/delivery/release.md)

## See a recovery in under a minute

With Git and Python 3.12, run the following from a terminal.

```sh
git clone https://github.com/zaidbinnaveed/Resurge.git
cd Resurge
git switch --detach v0.1.0
python -I scripts/demo.py
```

This reads an [archived, sanitized transcript](docs/implementation/diagnostics/P09-demo.txt). It requires no credentials, packages or cluster. In the fourth trial the payment service responds again, yet a deliberate verification control keeps the case escalated. For measured results from a fresh execution, see the [hosted lab](https://github.com/zaidbinnaveed/Resurge/actions/runs/53340534341) or follow the [operator guide](docs/delivery/operations.md).

## How it works

```mermaid
flowchart LR
  P[Transaction probes] --> D[Anomaly detector]
  D --> I[FastAPI and PostgreSQL]
  I --> B[Read-only investigation]
  B --> E[Evidence or escalation]
  O[Separate lab authorization] --> J[Broker and journal]
  J --> A[Argo CD sync]
  A --> K[Payment service]
  K --> V[Independent verification]
  V --> R[Recover or escalate]
```

- **Incident handling.** Python, FastAPI and PostgreSQL support scoped requests, idempotency, leased work and audit history. [API v1](tests/contracts/openapi.json) · [State machine](src/resurge/domain.py)
- **Investigation.** A fifth-neighbor detector flags sustained anomalies. Budgeted evidence-driven investigation (BEDI) can abstain when observations show symptoms without identifying a mechanism. [Methodology](docs/delivery/report.md)
- **Recovery.** A separate broker checks a short-lived grant, target identity and revision before a confined Argo CD sync. A verifier checks state and five fresh transaction receipts. [Security design](docs/adr/0007-lab-broker.md)

## What the evidence supports

|Question|Observed result|Boundary|
|---|---|---|
|Did the detector find disruptions?|35 of 40 fault episodes, including 5 of 10 pressure episodes|Seeded synthetic evaluation|
|Did BEDI identify component and cause?|22/24 (91.67%) versus 21/24 for the strongest deterministic alternative|Exposed development cases only|
|Could the lab recover safely in the tested scenario?|Three normal recoveries and one deliberate escalation|One separately authorized payment-selector scenario|

[Independent confirmation closed as INELIGIBLE](research/p07-disposition.md). Independent diagnostic superiority remains unestablished. The live reader abstained in all four disruptions. Autonomous root cause identification remains unverified. Controlled recovery validates the separately authorized remediation workflow.

## Scope and delivery

**Isolated educational demonstration only. Production readiness has not been established.** The owner accepted eleven high-severity package matches across three advisories only with the [documented restrictions](docs/implementation/diagnostics/P08-acceptance.md). Use disposable resources and ephemeral credentials. [Security reporting](SECURITY.md) · [License](LICENSE)

- Engineers — [Installation, configuration and troubleshooting](docs/delivery/operations.md), [lab recovery runbook](docs/implementation/phases/P08-validation.md), [architecture decisions](docs/adr/0001-foundation.md).
- Evaluators — [Report source](docs/delivery/report.md), [presentation and viva](docs/delivery/defense.md), [terminal recording](docs/delivery/demo.cast), [provisional course mapping](docs/implementation/COURSE_REQUIREMENTS.md).
- Reviewers — [Phase ledger](docs/implementation/PHASE_STATUS.md), [experiment register](research/README.md), [release checklist](docs/delivery/release.md).
