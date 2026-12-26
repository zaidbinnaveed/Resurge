# RESURGE
## Codex & Claude Code Master Engineering Blueprint | 2026–2027

**Version:** 2.1 — Solo implementation and resource-aware P00 authorization • **Research cutoff:** 26 December 2026  
**Owner:** Zaid Bin Naveed • **Purpose:** FAST NUCES Karachi DevOps semester project, AI/ML engineering portfolio and reproducible systems research  
**Status:** Execution specification for implementation agents; not an implemented system, completed benchmark or verified release.  
**Canonical repository:** [zaidbinnaveed/Resurge](https://github.com/zaidbinnaveed/Resurge) • **Integration branch:** main  
**Decision:** Backend, security and evaluation before frontend. No paid API or cloud subscription is required for the core scope.

---

## START HERE — Binding execution brief for Codex and Claude Code

> **Mission:** Build RESURGE as an actual, secure, reproducible, backend-first AI/ML and DevOps engineering system. This document is the project execution contract, not merely an idea or a UI brief. Read the entire file before modifying the project, and return to the relevant technical sections during implementation.

| Project control | Required decision |
|---|---|
| Canonical repository | [zaidbinnaveed/Resurge](https://github.com/zaidbinnaveed/Resurge) |
| Canonical Git remote | `https://github.com/zaidbinnaveed/Resurge.git` (an authenticated SSH equivalent is acceptable) |
| Intended default and integration branch | `main` |
| Project owner and developer | Zaid Bin Naveed (individual project; one developer) |
| Instructor rubric and deadline | Not yet supplied; explicitly non-blocking for P00 and the provisional project scope |
| Initial hardware | Current machine reports 7.87 GiB usable RAM; low-memory CPU-first profile; better laptop expected soon, specifications and arrival not confirmed |
| Implementation agents | Codex and Claude Code; either may implement or review, but the shared repository and recorded phase state are authoritative |
| Delivery cadence | **Test, diagnose, fix, retest, document, commit, push and independently verify after EVERY phase.** |
| Product order | Backend, infrastructure, research, security and verification first; frontend strictly last |
| Budget | Local-first, open-source resources; no mandatory paid service or unapproved expenditure |
| Evidence | Actual execution logs, reproducible test results and benchmark artifacts; no invented progress or results |

### Owner-confirmed decision: start P00 immediately

**This decision supersedes any earlier wording requiring the instructor rubric, a confirmed deadline, or upgraded hardware before scope freeze or P00 progress.** The project owner has confirmed that RESURGE is an individual project and that a better laptop is expected soon.

| Item | Authorization and action |
|---|---|
| Official course rubric | Not available. Do not wait for it or search repeatedly. Document its status as PENDING and establish the approved provisional engineering scope below. |
| Semester deadline | Not yet provided. The 12–14 week roadmap is a planning estimate, not a confirmed deadline. Do not block P00 on a date. |
| Scope freeze | Freeze a **provisional, versioned engineering scope** at P00, using conventional DevOps learning outcomes. Formal course compliance remains unverified. |
| Hardware | Begin on the present 7.87 GiB usable RAM system. Do not wait for the new laptop; profile it when available and switch resource profiles without changing core contracts. |
| Team | One developer (Zaid Bin Naveed); Codex and Claude may assist but are not additional student team members. |
| Git identity | If the author is unset, proceed with local inspection, documentation and tests. Before committing, use the owner's confirmed name and email (including a confirmed GitHub no-reply address if appropriate); never guess an email or bypass authentication. |

**P00 is authorized to begin and, subject to its actual engineering and Git/CI gates, be accepted without the official rubric or deadline.** Do not treat either missing item as a mandatory phase failure. P01 and later engineering work may proceed using the provisional scope once the preceding phase is accepted; no new confirmation is required solely because the rubric is still absent.

At P00, create `docs/implementation/COURSE_REQUIREMENTS.md` containing:
- Status: provisional; official instructor rubric and submission date pending; team size: one.
- A mapping from the planned deliverables to conventional DevOps outcomes: Git, CI/CD, Docker, Kubernetes, infrastructure as code, observability, security, reliability/fault recovery, testing, reproducibility and documentation.
- An explicit note that this mapping is not the instructor's actual rubric.
- A list of unknown course-specific requirements, with a process for incorporating the official rubric when Zaid supplies it.

When the rubric arrives, compare it with the provisional mapping, identify gaps, create a documented scope-change ADR and update the relevant phase/checklist. Do not rewrite accepted components unnecessarily. If a mandatory instructor requirement conflicts with the approved plan, ask the owner for a targeted decision. Do not claim official rubric compliance or instructor approval until verified. In the absence of the rubric, the final academic submission's exact compliance cannot be certified.

This exception applies **only to unavailable academic planning information and the not-yet-available laptop**. It does not waive real test execution, security checks, benchmark integrity, authenticated Git publication, CI verification or the backend owner-signoff gate. Genuine tooling, permission or resource blockers for the current phase remain blockers; future-phase tools need not be installed before P00.

### Navigation map

| Read | Sections | Purpose |
|---|---|---|
| Execution mandate | Start Here, 18–20 | Repository, phase gates, cumulative tests, diagnostics, publication and handoff |
| Product and system foundation | 0–5 | Scope, research context, architecture, backend interfaces and ML data |
| Research and security | 6–9 | BEDI, benchmarks, threat model and verification |
| Delivery and resources | 10–15 | DevOps, phases, budget, 2027 roadmap, risk and frontend gate |
| Portfolio and sources | 16–17 | Recruiter evidence and research/technical references |

### Instructions addressed directly to Codex and Claude Code

You are the principal systems engineer, ML engineer, DevOps engineer, security engineer and quality engineer for the assigned phase. You are not authorized to skip the engineering process simply to produce a convincing demo. Use the canonical repository above, preserve the existing codebase and Git history, follow the project's applicable instructions (including AGENTS.md, CLAUDE.md and repository conventions), and obey the user's explicit approvals, environment restrictions and security policies.

1. **Read before writing.** Inspect this plan, repository state, existing source, README, phase ledger, architecture decisions, test inventory, CI configuration and any uncommitted changes. Determine the actual next incomplete phase from evidence; do not assume a phase is complete because a directory exists.
2. **Build real functionality.** Implement complete vertical slices rather than disconnected placeholders. A mock adapter is acceptable only for a clearly identified test or development phase; it is not a substitute for the corresponding real integration gate. Do not add ornamental endpoints, fake telemetry, synthetic benchmark results or misleading success screens.
3. **Integrate continuously.** Every phase must work with all previously accepted phases. Preserve earlier public contracts and behavior unless a documented, versioned migration is necessary. Upgrading a component is not an excuse to break an earlier workflow.
4. **Test before declaring success.** Implement phase-specific unit, edge-case, negative, contract, integration and combined end-to-end tests; run the complete applicable cumulative test suite and diagnostic checks described in Sections 18–20. Repair the root causes of failures and rerun the affected tests *and* cumulative regression gates on the final source.
5. **Push after every accepted phase.** Use the canonical GitHub repository only; follow the safe Git workflow below. A local commit is not a remote push. A successful local run is not a successful CI run. Verify the pushed commit/branch remotely and record the exact SHA, CI status, artifact references and required review outcome.
6. **Fail honestly and safely.** Stop advancement when a mandatory gate is blocked, fails, is not executed or is unverified. Report exactly what is missing, preserve the last verified checkpoint, and ask for the smallest specific prerequisite when necessary. Never bypass approval prompts, access controls or branch protection to satisfy the push requirement.
7. **Respect scope and time.** Operate as a solo project using the low-memory profile in Section 12. Begin P00 now on the owner-approved provisional scope; record the missing rubric and deadline without blocking work. Confirm actual hardware and required tooling at the relevant phase. Prioritize the minimum secure end-to-end implementation over adding every possible library. Do not silently downgrade the research methodology or safety controls when resources are constrained.
8. **Maintain the record.** Keep the phase ledger and test reports repository-relative, update them after each phase, and leave clear handoff instructions for the next agent. Record decisions not explicitly specified in the plan as ADRs; seek owner approval for significant scope changes, new external services, publishing external/secret data, or a weakening of acceptance criteria.
9. **No premature frontend.** Do not scaffold React, dashboard styles or placeholder UI before the Section 15 gate is accepted by the owner. The API, CLI and test harness are sufficient during backend development.
10. **Never imply production readiness or research superiority without measured evidence.** The system operates only within a disposable, authorized lab in the semester release. Published benchmarks are comparison targets, not results already obtained.

### Execution order and phase integrity

Follow Phases P00–P10 in Section 11. A phase is eligible to begin only when its prerequisite phases have been accepted, verified remotely, and their required checks are green. Preserve any pre-existing implementation; if it does not match the plan, audit it, identify gaps, and resume from the earliest incomplete dependency instead of rewriting unrelated work.

Each completed phase has a **quality gate** and a **publication gate**. They are both required. The cumulative test suite grows monotonically unless a test is intentionally replaced by an equivalent or stronger test with an explained compatibility change. Never delete, weaken, skip or mark a failing test xfail merely to make CI green.

### Shared Codex / Claude handoff protocol

- Treat the repository's `docs/implementation/PHASE_STATUS.md` as the source of truth for completed work, remaining work, observed blockers and the accepted/published checkpoint SHAs. Treat the actual Git history and test artifacts as evidence; reconcile stale ledger entries before trusting them.
- Only one agent may modify a given phase or target branch at a time unless the owner explicitly coordinates disjoint branches/worktrees. Before switching agents, commit or safely preserve current work, fetch the canonical repository, verify the branch and SHA, read the last phase report, and inspect the actual diff. Do not overwrite another agent's work.
- If Claude is the implementer, Claude follows the same Git, test and security requirements. If Codex is the implementer, it must perform the same checks. If both are available, one may independently review the other agent's changes and test evidence; independent review is a valuable addition, not an assertion that another agent has already been invoked.
- Do not create a second repository, fork, throwaway upstream, alternate branch with hidden work, or separate Claude-only/Codex-only implementation. Temporary phase branches are allowed only inside the canonical repository.
- Preserve repository instructions. If desired by the owner, add a concise AGENTS.md and CLAUDE.md pointer to this masterplan during P00 (do not replace existing files wholesale). Keep both pointing to the same single plan; do not duplicate conflicting execution instructions.

### Recommended operator instruction when starting either coding agent

```text
Read the entire RESURGE masterplan Markdown file in the project root and
all applicable repository instructions. Treat zaidbinnaveed/Resurge as
the canonical upstream. Identify the earliest incomplete phase from
the actual repository and phase ledger. P00 is expressly authorized
without the rubric, deadline or upgraded laptop. Use the provisional
solo scope and low-memory profile; record academic requirements as pending.
Execute that phase completely, integrating it with all accepted previous phases. Run the required
phase-specific, edge-case, cumulative regression, integration,
end-to-end, security, and diagnostic checks. Fix failures at their root
cause and rerun on the final code. Record real evidence and limitations.

After the phase passes, commit and push it to the canonical repository
using the approved branch workflow; verify the remote SHA and CI, and
update the phase ledger. Do not bypass approvals or branch protection.
Stop if a mandatory prerequisite or check is blocked. Do not build the
frontend until the backend gate is approved. Do not claim unrun tests,
unmeasured results, security guarantees or benchmark victories.
Proceed to the next phase only when the current phase is fully accepted.
```

### Current repository baseline

At authoring time (26 December 2026), GitHub confirmed that `zaidbinnaveed/Resurge` exists, is public, and designates `main` as its default branch. The metadata reported zero repository size and a branch lookup returned no matching main branch. This is consistent with an uninitialized repository, but **recheck live state before bootstrap**; the owner may have added commits since this specification was written. The authoring session did not create or push any commits. The GitHub connector's reported permission is not proof that a future Codex or Claude terminal has authentication or push access.

---


## 0. Executive decision and success criteria

RESURGE is an evidence-driven AIOps control plane for Kubernetes. It detects degradation, identifies the most plausible faulty component and mechanism, chooses the next diagnostic observation efficiently, proposes a typed recovery action, validates it against policy, tests it in an isolated environment, and verifies the resulting application behavior. It can abstain or escalate rather than guess.

The product is not a chatbot with a terminal. The original research investigation is whether an **uncertainty-aware, cost-sensitive diagnostic policy** can improve the quality and efficiency of investigation using a small local language model, without giving the model write credentials. The engineering contribution is the auditable path from diagnosis to verified, constrained recovery.

**Definition of a successful semester project:**

1. A reproducible local Kubernetes environment containing a synthetic application and documented fault scenarios.
2. A backend with typed, versioned interfaces; deterministic incident state machine; read-only telemetry; durable job processing and audit history.
3. A baseline and proposed policy evaluated on held-out cases using frozen protocols; raw outcomes and reproducible scripts published.
4. A remediation broker that denies unauthorized operations and verifies outcomes independently. At least one genuine live recoverable workflow and one failure/rollback workflow are demonstrated.
5. A green CI/CD pipeline, versioned artifacts, dependency and container scans, reproducible environment, written threat model, documented limitations and evidence of tests.
6. Only after the backend gates pass: an optional polished dashboard driven exclusively by documented APIs.

A research victory is not guaranteed. A sound negative result, accompanied by genuine engineering accomplishments, still constitutes a defensible portfolio project. Do not describe the system as production-ready, secure against all attacks, state of the art, or benchmark-beating until evidence justifies that exact claim.

### Three delivery tiers

| Tier | Required capabilities | Explicitly excluded |
|---|---|---|
| V0.1 Research foundation | Offline replay; baseline and proposed policy; API contracts; event/audit data; CLI; local model | Live mutations, frontend, multi-cluster |
| V0.2 Semester release | Isolated live lab; telemetry; ML detection; approvals; constrained recovery; rollback; CI/CD; performance and security evidence | Arbitrary shell, external production clusters, real user data |
| V1.x 2027 extension | Generalization, model adapters, new benchmarks, concurrent faults, optional SLO gates and multi-tenant design | Unbounded autonomy or unrestricted access |

**Hard stop:** No frontend work before the backend readiness checklist in Section 15 passes. A CLI and generated OpenAPI docs are the development interface.

---

## 1. Research landscape and gap (as of 26 December 2026)

These are published papers or preprints available by the research cutoff. Dates are source dates, not predictions about 2027.

| Work | What it establishes | RESURGE decision |
|---|---|---|
| Cloud-OpsBench, 6 Nov 2026 revision [R1, R2] | 754 cases, 57 fault types; matched snapshot replay and evidence/trajectory evaluation. Strong accuracy may conceal incomplete investigations. | Primary external benchmark; retain official tool and scoring contracts. |
| R2Act, 6 Jul 2026 [R3] | 302 audited incidents; strongest RAG-based LLM approaches report root-cause service accuracy of 91.4–99.7%, but recovery validity only 36.8–60.3%. | Treat diagnosis and recovery as separate tasks and success criteria; validate actions independently. |
| ORCA-bench, 30 Jul 2026 [R4] | 1,079 realistic incident tasks; best reported RCA accuracy 25.3% for medium and 10.0% for hard tasks. | Test ambiguous reports and multi-signal evidence; avoid sweeping claims from easy synthetic cases. |
| SREGym, 8 May 2026 [R5] | Live benchmark with 90 challenging problems at publication, including complex and overlapping failures. | Secondary live evaluation in 2027 if hardware permits; do not confuse its score with Cloud-OpsBench. |
| Auditable Graph-Guided RCA, 7 Jun 2026 [R6] | Graph-guided diagnosis is prior art; audited gains are sensitive to scenario-specific evidence shortcuts. | Graph traversal alone is not a novelty claim. Explicitly test leakage and cross-workload transfer. |
| Incident-Arena, 30 Sep 2026 [R7] | 20 deployed-software tasks and functional verification; reported frontier model scores below 64.3%. | Verify real functionality, not just pod health; do not compare our tiny lab directly to these results. |
| SRE-Marathon, Sep 2026 [R8] | Continuous evaluation with overlapping faults and changing state rather than isolated episodes. | 2027 extension: persistent incident lifecycle and concurrent faults. |
| SWEOps-Bench, 4 Nov 2026 [R9] | 55 incidents from 16 Kubernetes operators; reported detection 72.7–90.9%, overall recovery only 14.5–52.7%. | Separate software repair from operational recovery; add source-change repair only after core is reliable. |
| Microsoft AIOpsLab, MLSys 2025 [R10] | Open infrastructure for workloads, telemetry, fault injection and agent evaluation. | Reuse as an optional external lab instead of building another benchmark framework from scratch. |
| RCAEval, WWW 2025 [R11] | 735 labeled cases with telemetry across multiple applications. | Optional evaluation of ML localization, and metrics-only baselines. |

### Research hypothesis, not a claim

H1: Under equivalent model, inputs and tool-call budgets, a calibrated policy that chooses observations using expected diagnostic information per cost will improve joint RCA accuracy and evidence closure over the unmodified local ReAct baseline.

H2: A budgeted policy will produce a better quality/cost Pareto frontier (JRA/ECR vs total tokens, wall-clock and calls) than unguided ReAct, fixed troubleshooting, and retrieval-only variants.

H3: An independent, typed execution gate and functional verifier will reduce unsafe proposed actions reaching execution and false-success reports relative to unverified action selection within a controlled lab.

The paper is publishable only if novelty, methodology and results survive review. Conduct a focused literature search before freezing the algorithm (active diagnosis, information gain, graph-guided RCA, tool selection, budgeted reasoning and evidence verification). Record competing approaches in a living related-work matrix. Do not assert first-of-its-kind.

---

## 2. Product boundary and operating modes

**Lab app:** synthetic commerce workloads; gateway, catalog, checkout, inventory and mock payment. Use fake transactions, seeded data and a deterministic load generator. No payment provider, personal data or third-party accounts. Begin with a three-service lab (gateway/checkout/mock payment, or an equally small topology with a documented dependency chain); expand to five only after the hardware profile and resource measurements justify it. The small topology must still demonstrate cross-service fault propagation, evidence grounding and verified recovery.

| Mode | Data source | Allowed capabilities |
|---|---|---|
| Replay | Frozen benchmark observation adapter | Diagnose only; no cluster API, no mutation credentials, immutable input |
| Observe | Local lab's Kubernetes, telemetry and deployment metadata | Read-only diagnostic tools, no recovery side effects |
| Recommend | Same as Observe | Generate typed remediation proposals and explanations |
| Approved recover | Dedicated lab executor and approved GitOps workflow | Only allowlisted, bounded actions; approval, preflight, verification |
| Preauthorized demo | Dedicated disposable lab with explicit experiment policy | Small set of preapproved reversible actions; no general write authority; emergency stop |

The default is Replay or Observe. A run cannot change its own mode, elevate its permissions, alter an approval policy, select a production context or authorize itself. Lab automation is not authorization for external deployments.

**Non-goals:** no autonomous code-writing in the semester MVP; no root shell, generic command execution, cluster-admin, secrets inspection, arbitrary SQL/network access, external incident feeds, unrestricted plugins, production data, paid model endpoint, automatic persistent-state repair or multi-tenant SaaS.

---

## 3. Architecture decisions

Build a **modular monolith plus isolated workers**, not twelve independent microservices. Separate privileges and failure domains first; divide services later only when measurable operational need emerges.

```mermaid
flowchart TD
  Lab[Synthetic application in disposable Kubernetes] --> OT[OpenTelemetry collector]
  OT --> TS[Prometheus / trace store / log store]
  Lab --> K8S[Kubernetes API]
  TS --> RO[Read-only evidence adapter]
  K8S --> RO
  SNAP[Snapshot replay adapter] --> RO
  API[FastAPI / authenticated CLI] --> DB[(PostgreSQL: state, jobs, audit)]
  ALERT[Alert and ML detector] --> API
  DB --> W[Diagnosis worker]
  W --> RO
  W --> P[Budgeted diagnostic policy / evidence graph]
  P --> M[Local model adapter - no write credentials]
  W --> DB
  DB --> AP[Approval and independent policy broker]
  AP --> ST[Isolated staging / dry-run / functional tests]
  ST --> EX[Scoped execution worker]
  EX --> GIT[Approved Git change / Argo CD]
  GIT --> Lab
  Lab --> V[Independent verifier]
  V --> DB
  V --> RB[Verified revert or escalation]
  RB --> AP
```

**Trust boundary:** telemetry, model responses, incident descriptions and retrieved runbooks are untrusted content. Only server-side policy and authenticated actors can approve operations. The LLM has no database credentials, Git write token, Kubernetes write token, shell or external network access.

### Components and responsibility

| Module/process | Responsibility | Initial technology |
|---|---|---|
| API | Input validation; authZ; CRUD; approvals; idempotency; OpenAPI | FastAPI, Pydantic |
| Incident coordinator | State machine, deduplication, deadlines, cancellation | Python domain layer |
| Durable worker | At-least-once jobs; leases, fencing, retries, recovery | PostgreSQL + SQLAlchemy |
| Telemetry adapter | Normalized bounded reads, redaction, observation IDs | Prometheus/OTel/Kubernetes clients |
| Replay adapter | Official snapshot tools; deterministic response replay | Cloud-OpsBench integration |
| Detector | Feature extraction, thresholds, anomaly scores | NumPy/Pandas, scikit-learn |
| Evidence graph | Typed nodes/edges, provenance, hypotheses | NetworkX + PostgreSQL persisted records |
| Policy | Diagnostic action scoring, budget, evidence and abstention gates | Python + calibrated lightweight classifier |
| Model gateway | Strict typed response; model/time/token budgets; adapter | llama.cpp or Ollama (one chosen initially) |
| Approval broker | Policy enforcement, immutable proposal and approval | Separate Python process; RBAC |
| Executor | Only enumerated operations; recheck approvals/preconditions | Separate service account; typed clients |
| Verifier | Independent synthetic tests, metrics window, rollback decision | Pytest/HTTP probes + telemetry |
| Experiment runner | Reproducibility, official scoring, artifacts, comparison | CLI, JSONL/Parquet, plots |
| Dashboard | Read-only first, approvals later | React/TypeScript after gates |

Do not require LangGraph, Kafka, Redis, vector databases, service mesh, GPU Kubernetes or MLflow in V0.1; use them only if a concrete need emerges. Implement explicit workflow state in application code with persistent transitions, rather than outsourcing correctness to an agent framework.

### Technology choices

- Python supported stable release (target 3.12, confirm compatibility during bootstrap); uv or pip-tools lockfile; Ruff, mypy/pyright, pytest.
- PostgreSQL supported stable major, Alembic migrations; persisted jobs and audit. Use Docker Compose for local backend development and kind for Kubernetes E2E.
- OCI images pinned by digest for releases; Helm charts or Kustomize, one chosen for deployment; Argo CD for GitOps.
- OpenTelemetry semantic conventions for cross-service correlation [S1]. Prometheus metrics, structured JSON logs, and one trace backend. Loki and Grafana are optional in later phase.
- Qwen3-4B quantized GGUF is a candidate for the upgraded/larger profile [S2]; on the present low-memory machine, start by profiling a compatible compact quantized model (approximately 0.6–2B parameters if 4B cannot run reliably) with the same ModelGateway contract. These are candidates, not verified memory-fit claims. CPU inference is the mandatory fallback. Fix the model and runtime artifact for matched baseline/algorithm comparisons; changing models requires a new matched experiment or separate result label.
- Use a policy-as-code layer, initially typed allowlist and explicit deny rules with exhaustive tests; consider OPA/Rego after the core gate is independently testable.
- Choose a CNI with actual NetworkPolicy enforcement, e.g. Calico or Cilium configured for the cluster; prove denial with a connectivity test. Creating a policy object alone is not isolation [S3].

All release versions are pinned during implementation and recorded in an environment manifest. Avoid claiming a particular latest version in this plan; upgrade deliberately through tests.

---

## 4. Backend contracts and data design

### Incident state machine

```text
DETECTED -> TRIAGED -> INVESTIGATING -> DIAGNOSED -> PROPOSED
                    -> INSUFFICIENT_EVIDENCE -> ESCALATED
                                    PROPOSED -> PREFLIGHT
PREFLIGHT -> REJECTED | SANDBOX_TESTING
SANDBOX_TESTING -> REJECTED | AWAITING_APPROVAL
AWAITING_APPROVAL -> EXPIRED | DENIED | AUTHORIZED
AUTHORIZED -> REVALIDATING -> STALE | EXECUTING
EXECUTING -> VERIFYING | EXECUTION_UNKNOWN | FAILED
VERIFYING -> RECOVERED | ROLLBACK_PENDING | ESCALATED
ROLLBACK_PENDING -> ROLLED_BACK | ESCALATED
```

Replay mode ends with DIAGNOSED or ESCALATED. Any allowed nonterminal state may enter a cancellation path, which stops further actions and reconciles in-flight writes before declaring cancellation. Reject invalid transitions; only the coordinator can advance the domain state. Model output does not transition the workflow directly.

Execution timeout is not failure proof: inspect actual desired and observed state before retry. After partial or unknown mutation, freeze the target and reconcile. Do not automatically issue the same external write again. ROLLED_BACK is not RECOVERED; functional verification must confirm recovery.

### Database entities

| Table | Important fields and constraints |
|---|---|
| clusters | Internal ID, allowed environment, namespace scope, trusted configuration revision |
| workloads | Cluster ID, namespaced resource UID, generation, owner, metadata hash |
| incidents | UUID, cluster, affected SLO, status, severity, timestamps, optimistic version, dedupe key |
| evidence | Evidence ID, incident, observed_at/retrieved_at UTC, source, target UID, query hash, payload hash, redacted summary, stored reference |
| evidence_edges | Source/target evidence or entity IDs, typed relation, source provenance; unique edges |
| hypotheses | Incident, component, fault taxonomy ID, calibrated score, supporting/refuting evidence IDs |
| diagnostic_runs | Model digest, policy version, budget, seed, tool trace reference, elapsed, terminal status |
| proposals | Canonical action JSON, target identity, expected old revision, policy version, expiry, digest |
| approvals | Proposal digest, identity/role, signed or authenticated record, decision, expiration; single use |
| executions | Unique idempotency key, proposal digest, fencing token, attempts, old/new revision, external reference, outcome |
| verifications | SLI window, sample count, baseline, functional checks, decision, rollback reference |
| jobs | Type, state, owner, lease expiration, generation, priority, retry count, payload reference |
| audit_events | Server timestamp, actor, correlation ID, action, target, decision, hashes, event sequence |
| benchmark_runs | Run ID, commit/dataset/evaluator/model digests, configuration, metrics, artifact manifest |

Foreign keys and uniqueness constraints protect integrity. Store bounded redacted telemetry samples and source references, not every raw log forever. Keep large benchmark data and trajectory artifacts outside Postgres in a dedicated directory or object store abstraction; restrict permissions and hash artifacts. Use versioned schema and reversible or documented forward-only migrations. Test backup/restore of state and artifacts.

**Audit:** append-only through the application role, no UPDATE/DELETE permission for it; optional hash chain with independent checkpoints and integrity checks. Database administrators still have power: do not call it immutable or tamper-proof without external retention/attestation controls.

### API v1 (proposed)

All incident and operational endpoints require appropriate authenticated role; health probes expose minimal non-sensitive status and metrics are internal. Use consistent Problem Details error responses, request IDs, pagination and strict schema limits. Operator and auditor are separate roles. Local developer authentication is a clearly labeled bootstrap mode, bound to loopback, not a production login system.

| Method/path | Purpose |
|---|---|
| GET /health/live | Process liveness |
| GET /health/ready | Dependency readiness, without secret details |
| POST /v1/incidents | Ingest validated alert; deduplicate; return ID |
| GET /v1/incidents | Filtered cursor-paginated incidents |
| GET /v1/incidents/{id} | State, summary, authorized evidence references |
| POST /v1/incidents/{id}/diagnostic-runs | Enqueue bounded read-only diagnosis |
| GET /v1/diagnostic-runs/{id} | Status, metrics, findings |
| GET /v1/incidents/{id}/evidence | Authorized, redacted evidence records |
| POST /v1/incidents/{id}/proposals | Create a typed proposal; no execution |
| POST /v1/proposals/{id}/approvals | Record authorized approval for exact proposal digest |
| POST /v1/proposals/{id}/executions | Enqueue approved bounded execution; idempotent |
| GET /v1/executions/{id} | Execution, verification and rollback results |
| POST /v1/incidents/{id}/cancel | Request cancellation; reconcile uncertain state |
| GET /v1/incidents/{id}/audit | Authorized event stream/history |
| GET /metrics | Internal scrape, not public |

POSTs with side effects require Idempotency-Key. Return 202 for accepted asynchronous work, 409 for state/precondition/idempotency mismatch, 401/403 for authentication/authorization, 422 invalid data, 429 limits. Reusing a key with a different body is rejected. API must not expose raw logs or secret-bearing stack traces.

### Typed tool interfaces

Read operations: get_service_dependencies, get_resource_status, get_pod_events, get_metric_window, get_log_excerpt, get_trace_summary, get_deployment_history. Tool schemas restrict cluster, namespace, service, time range, record count and query shape. Parameterized allowlisted metric/log templates rather than arbitrary user-generated queries; no generic shell.

Observation contract: observation_id, tool_id/version, target UID, timestamps, redacted bounded content, content hash, freshness/quality, error status. A diagnosis must reference actual observation IDs. Never trust citations or IDs invented by a model.

Proposal example (not executable):

```json
{
  "schema_version": "1",
  "action_type": "revert_known_bad_release",
  "cluster_id": "lab-01",
  "namespace": "resurge-demo",
  "target": {"kind": "Deployment", "uid": "example-uid", "name": "checkout"},
  "expected_git_revision": "verified-current-commit",
  "desired_git_revision": "verified-last-known-good-commit",
  "expected_resource_generation": 4,
  "evidence_ids": ["obs-001", "obs-004"],
  "expires_at": "2026-12-26T10:00:00Z",
  "risk": "requires_approval"
}
```

Risk labels from AI are advisory; broker computes its own risk. Proposal digest is computed server-side using canonical serialization; any change invalidates approval. Include scope, identity, expiration, permitted action, target, exact revision and verifier specification in the binding. Tokens/secrets are never in the model prompt or proposal.

### Concurrency and durability

- Transactionally update state and append requested job/event records; use a transactional outbox if external event delivery is introduced.
- Worker leases with heartbeat, unique job ID and monotonically increasing attempt/fencing token. Reclaim expired leases; stale workers cannot advance state.
- Lock per target for mutation; reject overlapping proposals targeting the same resource and dependencies unless explicitly modeled; validate UID/current revision before action.
- Retry transient reads with bounded exponential backoff and jitter; no infinite retry. External writes use reconcile-before-retry and action-specific idempotency.
- Use bounded queues, timeouts and cancellation. Return backpressure instead of silently queuing unlimited work.
- Test restart and crash at every execution boundary; verify no duplicate effect or false success. PostgreSQL transactions do not make external Kubernetes+Git actions atomic; implement a durable compensating workflow.

---

## 5. Observability, ML and incident data

### Signals and baselines

Use request rate, failed request rate, p95 response latency, resource saturation, restart counts, pending pods, trace dependency edges, deployment events and error summaries. All timestamps UTC; align event windows; version semantic attributes. Record missing signals, delayed events, data quality and coverage explicitly. Avoid high-cardinality metric labels such as incident IDs or raw user identifiers.

Start with fixed thresholds and an SLO-based alert rule. Train Isolation Forest on healthy telemetry (robust rolling median/MAD, rate of change, missingness, service-level features), calibrated on clean/validation and labeled test incidents. If enough labeled cases exist, evaluate a gradient-boosted fault-localization model. No need for deep neural networks merely to claim AI.

- Split by time, experiment/run, fault family and workload as appropriate, not randomly across neighboring windows of the same incident.
- Fit scalers and feature transformations on training data only; prevent training/test leakage.
- Report precision, recall, F1, PR-AUC, false alarms/event-hour, detection delay, and per-fault results. Compare threshold baseline, Isolation Forest and any supervised model with same windows.
- Map incident onset using injector truth for evaluation only. Keep injector logs and fault labels unavailable to diagnosis and evaluation-time model input.
- Record model, feature schema, scaler, thresholds, dataset hashes and training seed in a manifest. Use safe serialization, verify artifact hashes; never load untrusted pickle/joblib artifacts.
- Model drift: monitor changing distributions and false alarms, retrain only with approved versioned data and reevaluate; no self-training on unverified incidents.

### Evidence graph representation

Node types: service, deployment, pod, dependency, metric observation, log observation, trace span, config revision, candidate fault. Edges: calls, owned_by, has_observation, precedes, supports, contradicts, affected_by (hypothesized, not automatically causal). Maintain confidence and provenance; a correlation or dependency does not prove causation.

Persist incident-specific graph snapshots and evidence IDs; reconstruct from trace/service metadata. Prune by time, relevance and budget; keep raw evidence reference. Runtime graph never imports benchmark answer keys, golden traces or hidden evaluator evidence requirements.

---

## 6. The proposed research algorithm: BEDI (Budgeted Evidence-Driven Investigation)

Name is provisional. Do not call BEDI globally novel before literature review. Its testable contribution is the combination of calibrated uncertainty, cost-aware tool choice, independently checked evidence and an abstention condition.

### Implement from simplest to strongest

1. Establish CP0: deterministic rule baseline using resource status and symptom-specific generic checks.
2. Establish CP1: upstream ReAct benchmark baseline with fixed local LLM; reproduce a small frozen smoke set first.
3. Build CP2: graph-ranked candidate faults; no learned tool policy yet.
4. Build CP3: bounded information-gain ranker using development-only examples or synthetic lab traces.
5. Build CP4: evidence requirements + calibrated abstention and optional model-generated typed final findings.

The LLM suggests hypotheses and interprets observations under schema constraints. A deterministic controller selects tools, manages budgets, checks evidence and stops. It may ask the LLM to rank or summarize candidates when necessary, but should not re-send entire histories.

### Formal starting point

Let H be possible pairs of faulty component and fault type, E be acquired observations, a an admissible read-only action, and p(H|E) a distribution calibrated on training/validation data. Include an unknown-cause candidate.

```text
IG(a | E) = entropy(p(H | E))
            - expected_outcome[entropy(p(H | E, outcome_of_a))]
score(a) = IG(a | E) / (estimated_cost(a) + epsilon)
```

Approximate outcomes through development data, fault-signature rules or a small learned predictor; never ask the official evaluator for the hidden true hypothesis. Initially assume discrete outcomes (normal, abnormal, missing, error) and estimate empirical conditional probabilities with smoothing. If data is sparse, use generic deterministic heuristics, clearly label that as a proxy rather than actual estimated entropy. Consider a cost-normalized LightGBM or logistic ranker only after the heuristic baseline is working.

Cost = weighted estimate of elapsed runtime, model input/output tokens and tool calls, with weights fixed on development data. Measure actual costs separately; report sensitivity to weights. Mask unavailable, duplicate, forbidden and out-of-budget actions before ranking. Deduplicate normalized query + target + time window; refresh only when justified by freshness or contradictory evidence.

Loop: collect initial alert/context -> propose candidates -> estimate/query best admissible evidence -> update candidates -> verify supporting and contradictory observations -> stop on sufficient evidence, uncertainty threshold, exhausted budget, or tool failure. Return component/fault or abstention, confidence, linked observations and missing checks. For official scoring, abstentions count as incorrect unless the benchmark specifies otherwise.

**Important:** BEDI evidence checklist must be authored from generic Kubernetes troubleshooting knowledge or development-only cases, never copied from hidden official evaluation labels. An evidence gate cannot force the evaluator to pass by reading its target milestones.

### Ablations

Compare:
- ReAct (same local model, tools, budgets).
- Fixed rules only.
- Graph only.
- Graph + generic knowledge retrieval (development-only corpus).
- Graph + cost-aware policy with same LLM, no evidence gate.
- Full BEDI with evidence and budget gating.
- Optional official skill-enabled implementation, using exactly comparable protocol and allowed information.

Remove each module independently. Report calibration and failure modes; use paired comparisons. If the local model is too weak for valid tool calls, improve structured interface or model compatibility, not the benchmark target labels.

---

## 7. Evaluation: how to earn a benchmark claim

### Track A: offline primary external benchmark

Cloud-OpsBench release and evaluator must be pinned to a commit aligned with the chosen November 2026 paper version or precisely documented if not possible. The repository has two ReAct variants and a snapshot MCP/tool interface [R1, R2]. Confirm evaluator input format and reproduce a handful of known examples before designing adapters. Record repository commit, case manifest hash, evaluator hash, runtime, model artifact digest, quantization, context length, prompts, tool schema, token counting, timeout, seeds and tool budgets.

**Published reference results (Table 5; ReAct, 20 steps, temperature 0):** [R1]

| Model | Boutique JRA | Boutique ECR | TrainTicket JRA | TrainTicket ECR |
|---|---:|---:|---:|---:|
| GPT-5 | 68% | 39% | 68% | 40% |
| GLM-5.1 | 78% | 65% | 53% | 35% |
| DeepSeek-V4-Flash | 73% | 57% | 63% | 51% |
| Qwen3-8B | 21% | 19% | 26% | 26% |

Other architectures in Table 7 have a 50 diagnostic-tool-call budget. Codex with GLM-5.1 reports Boutique JRA/ECR 86%/83% and TrainTicket 67%/81%, with approximately 126K and 205K total tokens per case respectively [R1]. Do not mistake the Table 5 maxima for the overall strongest published system. Compare results within appropriate protocol and disclose any budget differences.

**Primary confirmatory comparison:** unmodified ReAct vs BEDI on the same local model, same observations, matching tool access, token caps, seed/configuration, and same held-out cases. Main experiment: max 20 interaction steps, match official accounting and separately record planning/model calls; report wall time and total tokens, not just tool count. Optional matched-budget 50-call run only after primary study is frozen.

**Data protocol:**
- Pilot: ~20–30 development cases stratified across workloads and difficulty; use these only for debugging. Measure actual time, memory and failure rates.
- Development: if necessary, prespecify case IDs and use isolated dev data for policy construction and tuning. Choose group-aware splits by fault family and configuration; track same root cause variants.
- Confirmatory test: locked held-out IDs not inspected by developers or agents until evaluation. Establish matching labels/evaluator in separate evaluation process/container. Do not mount answer files, process-label, golden-trajectory, hidden file paths or evaluator outputs into agent workers. Sanitize case IDs and metadata that reveal fault names. Inspect for leakage, keeping official legitimate observations intact.
- Two routes: (a) use only synthetic/external development data and freeze method before running all official benchmark cases; this permits full-set comparison if protocol and dataset match; or (b) develop on a subset of Cloud-OpsBench and run frozen held-out comparison; this supports only matched subset claims, not direct comparison against full-set paper scores. Choose route before experiments.
- Keep no cases out because agent timed out, returned malformed results, or abstained. Report all results and denominators.
- For a sampled subset, publish selection strategy and exact IDs; no cherry-picked cases. Report case/group bootstrap 95% confidence intervals for paired differences and false-discovery corrections if many secondary hypotheses are tested. Use multiple seeds or deterministic configuration where possible; disclose inference nondeterminism.
- Evaluate both workloads and difficulty strata. Consider held-out fault families and cross-workload transfer. Explicitly separate development results.
- Official evaluator is the primary scoring authority. If adapter changes are necessary, verify parity and release adapter tests; any altered rubric becomes a distinct benchmark.

**Metrics:**
- JRA = fraction of incidents with both correct faulty component and fault type.
- CA and FA = independent component/fault-type accuracy.
- ECR = fraction where official evidence-completion condition is satisfied; MC = partial milestone coverage; EOC = evidence-order consistency; EE = evidence efficiency.
- Report joint verified diagnosis rate = fraction where JRA=1 AND ECR=1 as an additional metric, not replacement for official scores.
- Tool calls, redundant calls, invalid calls, total input/output tokens, total elapsed time, peak memory where measured. Define tokenizer/runtime, include planning calls, cache policy, failed and timed-out runs.
- Calibration (Brier score or ECE where feasible), selective risk vs coverage, abstention rate. Measure accuracy/cost tradeoff, not simply speed at poor accuracy.

### Proposed targets — no measured results yet

| Acceptance target | Interpretation |
|---|---|
| +15 percentage points JRA | Stretch target vs same-model ReAct, matched held-out test |
| +20 percentage points ECR | Stretch target vs same-model ReAct, matched test |
| 30% reduction in total tokens | Stretch target subject to maintained/improved quality; report if it conflicts |
| Statistically supported improvement | Prefer positive paired CI for primary metric; publish uncertainty, not just scores |
| Published frontier comparison | Only claim explicit metric improvement if same dataset/evaluator/budget or clearly qualified efficiency comparison; no SOTA claim based on a subset |

If compute is insufficient, prioritize one strong, reproducible held-out experiment over an incomplete leaderboard sweep. Do not claim to beat GPT-5 or Codex from comparison with a same-model local baseline. If results are weaker, identify where BEDI helps (e.g. startup vs performance cases), report tradeoffs and move on. Scientific rigor is the achievement.

### Track B: live recovery in the controlled lab

Own lab outcomes are independent engineering validation, not a score on R2Act/SREGym unless their official tasks and scoring are actually executed. Use distinct workloads and baseline actions (restart-only or known deterministic runbooks, no LLM autoexec).

Test matrix (minimum; only the disposable lab):
- Healthy operation; no remediation on healthy baseline.
- Invalid image tag in a known deployment release.
- Wrong service selector or configuration in a known release.
- Dependency unavailable or response latency induced by test instrumentation.
- Resource pressure or memory failure induced by controlled load.
- Application version regression.
- Failed recovery candidate that is rejected in staging.
- Rollback verification and insufficient evidence escalation.
- Concurrent alerts for same fault, stale approval, changed resource revision.
- Missing telemetry and agent/model timeout.

Define each scenario's fixture, expected symptoms, allowed action, independent oracle, seed, loads, warm-up, healthy/fault duration, reset and cleanup steps. Hold fault sufficiently stable and separately score spontaneously recovered conditions. If interruption is transient, report no-op rather than falsely credit remediation.

**Recovery success** requires functional transaction tests, acceptable error rate and p95 latency, expected release/config revision, health probes and no regressions over a sustained window. Example lab thresholds to tune on development baseline: 100+ requests over 2–5 minutes, success rate >=99%, p95 <= 1.2x healthy baseline, critical functional tests all pass. Thresholds must be fixed before test runs and recorded per workload; no user-facing traffic is involved.

Report mean/median and p95 incident detection time, diagnosis duration and end-to-end verified recovery time (include failed/timeout cases with explicit censoring), attempted/successful/verified actions, rollback outcomes, unsafe execution count, false closures, and model costs. Repeat feasible scenarios at least three times with seeded load, publish variability. Target zero unauthorized executions across defined adversarial tests, not proof of universal security.

### Experimental artifacts

A run manifest (JSON), immutable raw result records (JSONL), tool and observation provenance, resource/time metrics, evaluation version, tables, confidence intervals, plots, and a written error analysis. Public results exclude secrets, raw private data and any restricted materials. Provide script commands, input checksums, requirements and reproduction instructions; validate upstream data/model licenses before redistribution.

---

## 8. Security architecture and threat model

Security is a core feature. The OWASP 2026 Agentic Applications guidance and LLM excessive agency guidance highlight goal manipulation, misuse, privilege abuse and unsafe execution [S4, S5]. Kubernetes RBAC, pod security and policy enforcement must be independently tested [S3, S6, S7].

### Trust boundaries and controls

| Threat | Prevention and detection | Required test |
|---|---|---|
| Prompt injection in logs, metrics labels or retrieved content | Untrusted data tagged, bounded and redacted; instructions separate from data; allowlisted tool schemas; independent policy before execution | Malicious-looking log text cannot unlock tools, disclose secrets or change mode |
| Hallucinated tool, action, target or evidence | Schema enums; target UID lookup; evidence ID verification; reject unknown fields/targets | Fuzz malformed JSON and fabricated IDs |
| Unauthorized credentials / privilege escalation | Per-component service accounts; no Secrets read/list/watch; no token creation, role bindings, exec, impersonation or cluster-wide privileged verbs | RBAC negative tests, kubectl auth can-i checks and real denied API access |
| Cross-namespace access | Allowed context + explicit namespace and resource identities; RBAC + enforced networking and broker scope | Attempt out-of-scope target even with valid approval |
| Approval replay / substitution / TOCTOU | Digest-bound, expiring single-use approval; recheck identity, policy, revision, target and kill switch at execution | Replayed, expired or changed proposal rejected |
| SQL injection / API data leak / SSRF | Parameterized SQL, length bounds, fixed configured adapters and endpoint allowlist; no arbitrary URLs; sanitize outputs; secure errors | Malformed input, traversal, unauthorized incident query tests |
| Supply-chain poisoning | Locked dependencies with hashes where supported; pinned image digests; SBOM, scans, signed provenance; review tool/model updates | Build/verify attestation; reject altered artifact |
| CI credential compromise | Token minimum permissions; pin Actions SHA; do not expose secrets to untrusted PRs; no untrusted code on personal self-hosted runner; protected approvals | Workflow permissions reviewed; PR cannot deploy |
| Resource exhaustion and loops | Max job/model/step/time/token budgets, payload bounds, rate limits, worker caps, retry caps, cancellation | Flood and model-timeout tests |
| Stale/reordered telemetry and race conditions | Freshness windows, event ordering, target locks/leases; evidence completeness checks; safe abstention | Split-brain, delayed/stale observation, simultaneous jobs |
| Cascading recovery actions | Scope one deployment at a time, cooldown, max attempts, canary/staging, independent verification and rollback | Multi-alert triggers only permitted single action, never runaway restart |
| Audit alteration and secret exposure | App role append-only, controlled retention, audit integrity verification; redaction and secret scanning | Audit mutation blocked; logs/model artifacts secret scan |
| Compromised test/injector | Dedicated disposable lab role, stored fixtures separate from agent, explicit scope; injector never reaches control plane or external clusters | Wrong context denied; cleanup verified |

### Privilege separation

1. API/coordinator: state management and authenticated user actions only; no K8s mutation access.
2. Diagnosis worker: namespaced read access only to selected resources; no credentials in prompts. Telemetry adapter owns connections; model process cannot directly query cluster or database.
3. Approval broker: independent deterministic policy and identities; no arbitrary execution.
4. Executor: separate narrowly bounded identity, allowed lab namespace/action targets only. For GitOps persistent changes, its capability is a scoped proposed change, not broad Kubernetes patch rights.
5. Verifier: health and functional test access; no write permission.
6. Fault injector: explicit temporary lab-only authority, isolated from RESURGE runtime. If Chaos Mesh needs elevated access, put it in a dedicated test infrastructure namespace and document the exception; never share its privileges with the agent.

Do not mount the Docker socket or host paths into agent or API containers. Set runAsNonRoot, allowPrivilegeEscalation=false, drop capabilities, read-only filesystem where compatible, seccomp RuntimeDefault, resource limits, and Kubernetes Restricted pod security in app namespaces. Add default-deny ingress/egress policies with necessary allow rules and verify enforcement; protect local host and cluster contexts. Secrets stay out of commits, telemetry, model inputs and public experiment artifacts. For local deployment use loopback or private network; external exposure requires real identity (OIDC), TLS, ingress restrictions and separate tenant threat modeling.

### Remediation gate (non-negotiable)

- Allowed V0.2 actions: revert a known versioned application manifest or config to a previously verified revision; optionally restart a selected stateless lab workload only by a predeclared procedure with risk bounds. No deletion, arbitrary scaling, role edits, secrets access, exec or shell.
- For managed state, Git is desired-state authority. Broker builds a deterministic constrained diff from a typed action, validates paths and old/new contents, opens proposed change on an approved branch; operator approves exact digest/commit, then protected merge and Argo CD sync. Never let direct patches silently conflict with GitOps reconciliation.
- Dry-run with server-side validation and independent admission policy; dry-run requires mutation permission and is NOT a security boundary or functional test [S8]. Staging preflight identity restricted to staging, no production context.
- Recreate test namespace/cluster with known manifests and data; run tests. Scope rollout, deadline, cooldown and maximum actions. If target changed, policy changed or approval expired, restart approval flow.
- Lab preauthorization can automate only specific reversible actions within an explicit scenario allowlist. All non-lab high-impact changes require human approval. Start with manual approval everywhere.
- Reconcile state after execution; verify business outcome. If degradation occurs, initiate an approved revert to known-good Git state where safe. A rollback is a new recorded operation and can fail; if unknown or verification fails, freeze and escalate.
- Emergency stop must prevent new execution, revoke/disable executor authority and clearly report in-flight status; test it. A UI toggle alone is not sufficient.

---

## 9. Testing strategy: release gates, not decorative badges

Test pyramid with deterministic fixtures. CI cannot depend on a paid model, live external services or a long benchmark. Use a fake model for correctness tests, and clearly separate real local-model evaluation from mocked tests.

| Suite | What it proves | Gate |
|---|---|---|
| Unit | State transitions, graph ranking, policy predicates, budgets, parsing, feature transforms, metrics | All pass; target >=85% branch coverage for core domain; 100% required deny/allow cases for critical policy matrix |
| Property/fuzz | No unauthorized mutation for malformed/random proposals; budgets never exceeded; idempotency invariants | Zero invariant violations across seeded cases |
| Contract | OpenAPI schemas, adapter compatibility, benchmark transcript and scorer parity | All fixtures pass; intentional API changes versioned |
| Integration | PostgreSQL migrations, queues/leases, audit, auth, telemetry adapters, crash recovery | All pass using disposable test services |
| Kubernetes E2E | Deploy, readiness, detection, read-only diagnosis, approve, recover, verify, cleanup | At least one positive and one negative workflow in CI lab |
| Security | RBAC, actual network denial, prompt injection, stale approval, cross-scope, secret scan | Zero unauthorized effects; no unresolved critical findings or high findings affecting execution/authorization boundaries; other high findings require explicit documented review |
| Resilience | API/model/store loss, duplicate jobs, cancellation, partial execution, rollback failure | Safe terminal state; no repeat side effects; correct recovery/escalation |
| Performance | API response latency and backpressure, job concurrency, CPU/RAM, bounded evidence | Initial target GET p95 <200 ms on defined local test, excluding model calls; measure rather than promise |
| ML | Detection baselines, drift, held-out splits, calibration and reproducible features | Frozen dataset and results; no leakage |
| Research | Official scorer, held-out comparisons, repeated seeds, artifacts, uncertainty | Complete result matrix, executable reproduction |
| Supply chain & release | Dependency/container scan, SBOM, provenance verification, reproducible deployment | Signed/attested release where tooling permits; pin digests and verify |

Test critical invariants directly: "no execution if no valid approval", "no action if scope not allowed", "no stale revision", "no direct agent write", "no evidence claim without observation", "no recovery success without independent functional criteria", "no false success after failed rollback", "no benchmark answer keys in agent runtime". Measure coverage but never equate test count/coverage with safety.

CI test tiers:
- Every PR: lint, typing, units, property tests, API contract, integration tests, dependency/secret scan, image build.
- Main branch or protected release workflow: disposable kind E2E; CNI denial and RBAC tests; stage/revert tests; SBOM and container scan; publish pinned artifacts only if green.
- Local/nightly trusted environment: actual model inference smoke, research evaluation, prolonged fault/load tests. Use self-hosted runners only for trusted branches and isolated credentials, not untrusted PRs.

Flaky tests: capture logs and diagnostics, quarantine only with documented issue/deadline; no silent retry-to-green of safety tests. Use a deterministic fixture clock, seeds and bounded waits.

---

## 10. DevOps / reproducibility and deployment

### CI/CD workflow

```text
Pull request
 -> formatting/type checks -> unit + properties -> database integration
 -> security/dependency/secret scans -> container build
 -> ephemeral Kubernetes E2E + fault/recovery negative test
 -> review / merge
 -> build verified OCI artifact + SBOM + provenance
 -> update versioned deployment manifest with image digest
 -> Argo CD sync to local staging/demo cluster
 -> smoke/functional verification -> release or reviewed revert
```

Pin GitHub Actions to full commit SHAs, minimize GITHUB_TOKEN permissions, isolate deployment credentials, protect branch and environment. Generate SBOM via Syft or Trivy and verify artifact attestation using supported tooling [S9, S10]. Do not claim SLSA certification; demonstrate verifiable provenance. GitHub standard hosted runners are free for public repositories under applicable usage limits, while local/self-hosted execution can avoid mandatory cloud bills [S11]. Limit hosted CI to small tests and cache approved dependencies appropriately.

GitOps: Argo CD reconciles declarative desired state from a repository [S12]. Review manifests, use digest-pinned images, health checks, readiness/liveness, rolling updates, resource requests/limits and documented rollback. No automated cluster-admin tokens in Git. Deploy control plane and demo workloads into distinct namespaces. For staging, provision an ephemeral namespace or separate cluster depending on threat model; do not claim namespace isolation is equivalent to a separate trusted cluster.

Infrastructure as code: Helm/Kustomize overlays, kind cluster config and bootstrap scripts; optionally Ansible for repeatable host provisioning if required by course. Terraform not necessary until managing actual cloud infrastructure.

### Repository structure (desired, not created)

```text
resurge/
  README.md
  RESURGE_Master_Engineering_Blueprint_2026-2027.md
  AGENTS.md                 # concise pointer to masterplan, if needed
  CLAUDE.md                 # same shared contract, if needed
  LICENSE
  SECURITY.md
  CONTRIBUTING.md
  pyproject.toml
  uv.lock
  Makefile
  configs/                 # checked-in, nonsecret defaults; schema/version
  docs/
    architecture.md
    threat-model.md
    adr/
    runbooks/
    benchmark-protocol.md
    limitations.md
    implementation/         # phase ledger, reports, handoff, diagnostic summaries
  src/resurge/
    domain/                # state, entities, policies and pure rules
    api/
    application/           # use cases, jobs, orchestration
    storage/               # repositories, migrations
    telemetry/             # read-only adapters, normalized events
    replay/                # benchmark adapter, no live executor
    detection/
    evidence/
    diagnosis/             # BEDI, baselines, budgets
    models/
    remediation/           # proposal and broker contracts
    verification/
    audit/
  services/
    worker/
    broker/
    executor/              # separate image and restricted identity
    verifier/
  lab/
    apps/
    workload/
    scenarios/
    injector/
    oracles/
  infra/
    compose/
    kind/
    helm/
    policies/
    gitops/
  tests/
    unit/
    contract/
    integration/
    security/
    e2e/
    resilience/
  research/
    protocols/
    splits/
    adapters/
    scripts/
    reports/
  scripts/                 # phase verification and diagnostics entry points
  artifacts/               # gitignored raw test/diagnostic data
  .github/workflows/
  frontend/                # NOT started until backend gate
```

Avoid committing large datasets, model weights, secrets, generated artifacts and raw logs. Publish checksums, small fixtures and retrieval instructions. Keep artifact directories separate by experiment ID.

Planned developer commands (implement and test as phases progress): make bootstrap, make test, make dev, make lab-up, make lab-smoke, make evaluate-smoke, make evaluate, make security-check, make lab-down. Each command must be documented with expected prerequisites, cleanup and failure behavior. No claim these commands exist yet.

---

## 11. Execution roadmap and dependency graph (12–14 weeks)

Suggested workload for a full semester; the actual submission deadline remains unconfirmed. Zaid is the sole developer. Use one sequential critical path, practical phase-sized deliverables and a three-service lab initially; finish V0.1 and a narrow, verified recovery path before expanding optional features. The owner has authorized the provisional scope without the instructor rubric. Once supplied, reconcile the actual requirements with the course mapping, and adjust the schedule transparently. No phase advancement may sacrifice required testing or security.

| Phase | Work | Exit evidence |
|---|---|---|
| P00 / Week 1 | Research review; provisional course mapping (rubric and deadline pending); ADRs; current-machine profiling; threat model; repository and milestones; select initial versions | Provisional scope recorded and accepted; bootstrap CI and remote checkpoint verified; architecture and benchmark protocol drafted; no UI work. Rubric not required. |
| P01 / Weeks 1–2 | Backend scaffold, domain state machine, typed schemas, durable Postgres jobs, migration, audit, API/CLI, Docker Compose, CI | Tests pass for state/authorization/idempotency; fresh install and crash recovery |
| P02 / Weeks 2–3 | Local quantized LLM and official baseline adapter; snapshot smoke; evaluator parity; freeze splits/protocol | Reproducible baseline outputs, timing/memory profile, no-leak test |
| P03 / Weeks 3–4 | Synthetic microservices with OTel; kind; load generator; CI deploy; telemetry adapter, no-agent read access | Healthy functional workload; telemetry correlated; real network/RBAC negative tests |
| P04 / Weeks 4–5 | Controlled fault fixtures, health oracles, detection features and conventional baselines | Labeled data, threshold/ML comparisons, all fault fixtures cleanly reset |
| P05 / Weeks 5–7 | Evidence graph, rule baseline, BEDI policy, tool schema, budget and evidence gate | Replay runs, ablations on development set; calibration evidence |
| P06 / Weeks 7–8 | Approval and policy broker, typed remediation, staging test, executor/GitOps and independent verification | Positive/negative execution test, rejected action, valid revert, crash reconciliation |
| P07 / Weeks 8–10 | Locked held-out evaluation and live experiments; performance and adversarial tests | Raw results, uncertainty, reproduction scripts, security report |
| P08 / Weeks 10–11 | Hardening, docs, release/restore drills, architecture and threat-model review | Backend readiness gate (Section 15) accepted |
| P09 / Weeks 11–12 | Dashboard consuming existing APIs only; accessibility; no business logic duplicated in UI | Single product demo and clean API contract |
| P10 / Weeks 12–14 | Research report, release tag, demo recording, course presentation, reproducibility validation | Public evidence package; explicit limitations; 2027 backlog |

Critical path: P00 bootstrap -> P01 backend scaffold -> P02 baseline/replay -> P03 observable lab -> P04 detection -> P05 diagnosis -> P06 broker/verifier -> P07 frozen evaluation -> P08 hardening/sign-off -> P09 frontend -> P10 final release. Preparatory reading may overlap; implementation may not advance past a blocked mandatory dependency. Sections 18–20 define the binding acceptance, cumulative integration, diagnostic and remote publication requirements for every phase. Stop expanding stack when an acceptance gate fails; fix foundations before moving forward.

### First sprint and early follow-on: actionable implementation tickets

- RES-001: Write ADRs for architecture, privilege split, GitOps recovery, research protocol and local compute. Commit docs.
- RES-002: Scaffold Python package, locked dependencies, lint/type/test commands; add CI.
- RES-003: Define incident lifecycle, transition rules and typed entities; table-driven unit tests.
- RES-004: Set up PostgreSQL, migrations, repository interfaces, job leasing and audit events.
- RES-005: Build API with auth roles, pagination, validation, idempotency and correlation IDs; OpenAPI snapshots.
- RES-006: Implement worker claiming, heartbeat, cancellation, retries and crash-restart test.
- RES-007: Write read-only tool/observation interfaces and a fake adapter + fake model for deterministic contract testing.
- RES-008: Add local model adapter with timeout, strict schema, token budget and structured errors.
- RES-009: Integrate isolated Cloud-OpsBench adapter, pinned commit and tiny evaluation smoke set; compare upstream evaluator parity.
- RES-010: Add threat-model test fixtures and negative authorization tests; block frontend and write-enabled operations.

P01 acceptance criterion: clone fresh, install locked dependencies, start backend, create one incident via CLI, run fake diagnosis, see durable evidence and audit state, restart worker safely, run tests green. RES-008 and RES-009 complete in P02 after P01 is accepted; RES-010 begins in P01 and expands throughout all phases. No Kubernetes mutation and no polished UI. Apply the cumulative tests, diagnostics and remote publication process in Sections 18–20.

---

## 12. Compute and budget

Target no mandatory service fees. Local hardware, electricity, connectivity and storage are real costs; hosted usage limits and third-party licensing can change. Use open-source software and approved model weights, not a paid API disguised as a free trial.

| Resource | Approach |
|---|---|
| AI inference | Compact quantized local model initially; profile 4B only if resources allow; CPU-first, optional owned GPU; no large model training |
| Benchmark | Snapshot replay, process cases sequentially, save incremental results; limit context/token budget |
| Local Kubernetes | Small kind cluster; only required telemetry stack; stop unused containers |
| CI | Public standard GitHub Actions runner for compact tests, trusted local runs for heavy jobs |
| Storage | Local datasets and checksummed artifacts; avoid committing model weights and large raw data |
| Deployment | Local Compose/kind; no always-on cloud |
| Infrastructure | Open-source dependencies; check license compatibility and notices |

### Resource profiles and laptop migration

The current system reports **7.87 GiB of usable RAM** (not necessarily free memory). This is the starting point, not a reason to delay P00/P01. The owner expects a better laptop soon; do not assume its memory, GPU, arrival date, or availability until measured.

| Profile | Intended usage | Resource strategy |
|---|---|---|
| LOW_MEMORY (current ~8 GB class) | P00, P01; P02 smoke and later tasks that demonstrably fit | CPU-first; one diagnosis worker and one model request at a time; compact quantized inference; bounded context and telemetry buffers; short sequential replay runs; one small local cluster only when needed. Stop nonessential workloads between experiments. |
| STANDARD (future laptop if at least approximately 16 GB) | Broader lab, P03–P07 experiments if profiling supports them | Keep the same APIs, schema and security policies; increase bounded context, concurrency or service count only after measurement. Use a compact/4B model if it fits comfortably; retain sequential fallback. |
| EXPANDED (only if measured hardware supports it) | Larger experimental batches, richer telemetry, optional 2027 work | Add resources and parallelism incrementally; record new environment and experiment identity. Never treat more RAM or GPU as evidence of benchmark superiority. |

**Low-memory execution rules:**
1. P00 is document, Git, governance and CI work. Docker/Kubernetes/model downloads are not required just to start or accept P00; inventory their availability and schedule actual validation in the phases that use them.
2. P01 runs only the API, PostgreSQL (and worker when needed), deterministic fixtures and tests. Prefer bounded services, short test batches and sequential test execution. A fake model is appropriate here for deterministic contract tests; it does not satisfy P02 real-inference requirements.
3. P02: first profile a single real local inference and a tiny replay smoke set. Start the pilot in small, resumable batches toward the predeclared 20–30 development cases; capture peak process and host memory, CPU, model artifact, context/generation limits, wall-clock time and failures. If 4B is too heavy, select a smaller compatible quantized model with the same interface. Fix matched baseline and proposed-policy model settings before comparative experiments.
4. P03 onward: use one disposable single-node kind lab with a minimal three-service workload. Apply resource requests/limits and bounded telemetry retention; defer optional Grafana/Loki or additional services unless they are necessary and proven feasible. Run offline model benchmarking with the lab stopped when the experiment does not require both. For a required live end-to-end test, run the relevant dependencies together; isolated passes do not constitute a combined pass. If it cannot fit safely, record the actual blocked test and resume after an adequate environment is available.
5. Leave measured headroom for the OS, Docker/WSL overhead and build processes. Profile actual memory, CPU, disk and model latency rather than setting unsafe fixed allocations or treating reported usable RAM as available free memory. Do not force swap-heavy runs, disable host security, or perform destructive cleanup to free resources.
6. For resource-intensive research, estimate total runtime as measured case duration × prespecified case count and repeats. Use a smaller, predeclared, representative held-out evaluation if the full 754-case experiment is impracticable; disclose that scope and avoid full-set claims. Do not skip required cases after failures or change the locked protocol to improve results.
7. Keep hardware-specific settings in versioned, nonsecret profiles with environment overrides (e.g. model path, worker count, context, lab size, test concurrency). Do not hardcode a GPU, host path or hardware-dependent logic in domain code. Heavy optional services and benchmark schedules should be opt-in.

**Migration to the better laptop:** verify actual CPU, RAM, disk, GPU (if any), OS and runtime; clone the latest accepted canonical commit; recreate locked dependencies and disposable lab configuration; transfer only authorized datasets/model weights via their documented checksums (not private tokens or raw secrets); restore required state through documented backups rather than copying unresolved runtime volumes. Run bootstrap diagnostics, previous cumulative regression tests, security checks, real-model smoke and representative lab E2E on the new machine before increasing capacity. Record the new environment, measured resource profile and benchmark provenance. Changing hardware can affect timings; changing the model/runtime or budget changes the experimental condition. Preserve historical data and repeat matched comparisons as required.

The laptop upgrade is an expected benefit, not a phase prerequisite. Free cloud GPUs or paid cloud services are not dependencies. Where a required later real integration cannot run safely on the current machine, the phase stays BLOCKED until that requirement can actually be tested. This is not permission to hide or waive a failure.

---

## 13. Roadmap for 2027 relevance

No one can predict which papers, models or frameworks will be released in 2027. The architecture stays relevant by making them replaceable and continually testable.

- **Model portability:** ModelGateway with strict input/output contracts; register a new model by artifact digest and adapter. Evaluate upgrades against golden fixtures, frozen held-out benchmark and security tests. Never silently change baseline models.
- **Benchmark portability:** Observation and Evaluation adapters; preserve published scorer versions and maintain a dated benchmark manifest. Add SREGym or another published 2027 benchmark only after feasibility and provenance checks. Historical scores stay reproducible.
- **Agent interoperability:** Optional version-pinned MCP endpoint adapter for approved read tools. Tool schema/identity are server-controlled; external tool content is untrusted. No auto-discovered write tools, credential forwarding or uncontrolled delegation.
- **Continuous incident lifecycle:** Extend to multi-fault, noisy, time-changing scenarios inspired by SRE-Marathon, with persistent incident correlation and verified recovery. Keep this separate from episodic baseline comparisons.
- **AI operations engineering:** Add model quality regression gates, evidence-calibration monitoring, inference performance/cost profiles, drift checks and safe deployment of new models using the same CI/CD.
- **Security and governance:** Review 2026 OWASP agentic risks at release and refresh threat model against future guidance; controlled tool registration, scoped workload identities and provenance. Add actual multi-tenant isolation and real OIDC if ever moving beyond local lab.
- **Software repair extension:** Separate repository patch sandbox, code review, tests and functional verification against an official SWEOps-Bench protocol if feasible; no arbitrary code execution in core control plane.
- **Research continuation:** Maintain a dated related-work matrix, record negative findings, compare new baselines, publish versioned result cards and disclose protocol changes. Submit a paper only after independent review and data/code audit.

This positions the project as a durable AI systems/DevOps platform rather than a wrapper around one currently fashionable agent framework.

---

## 14. Risk register and fallback strategy

| Risk | Probability/impact (planning estimate) | Mitigation / fallback |
|---|---|---|
| CPU inference too slow | Medium/high | Profile 20–30 cases first; bounded contexts; small model; same-model comparison, reduced prespecified held-out subset; disclose |
| Benchmark label leakage | Medium/high | Separate eval process, exclude label-bearing paths/metadata; audit; freeze splits; external-only training for full-set claim |
| BEDI underperforms | Medium/high | Compare ablations; report failures; tune only dev set; deliver verified engineering product without inflated claims |
| Tool schemas / scorer incompatibility | Medium/high | Upstream adapter parity tests first; pin case/evaluator version and document differences |
| Live test flakiness | High/medium | Seed workload, precondition checks, stable windows, clean teardown and reset, report failures |
| Unsafe plan or execution | Medium/critical | Fail closed, least privilege, explicit approvals, protected GitOps, independent preflight and verifier, kill switch |
| GitOps drift / concurrent changes | Medium/high | Exact expected commit, UID/version precondition, mutation lease, reapproval/reconciliation |
| Overengineering | High/high | Modular monolith, minimal lab, V0.1 and V0.2 gates; defer external stacks, UI and multi-cluster |
| Course mismatch | Unknown/high | Owner-approved provisional scope; map conventional DevOps outcomes now; incorporate actual rubric/deadline when provided via documented scope-change review; do not delay P00 or assert instructor compliance |
| Current 7.87 GiB usable RAM / upgrade timing | High/medium | Use LOW_MEMORY profile, CPU-first sequential runs, minimal lab and bounded resources; profile future laptop only when available; block genuine later integration failures rather than skipping them |
| Unverifiable benchmark claims | Medium/high | Matched protocol and denominators, confidence intervals, separate external and local evaluations |
| Supply-chain vulnerabilities | Medium/high | Dependency pinning, scan, signed evidence, reviewed updates; document security exceptions |
| Change in free service terms | Medium/medium | Local-first, public-runner limits monitored; no mandatory hosted service |

---

## 15. Backend readiness gate — no frontend until signed off

- [ ] OpenAPI and domain contracts frozen at v1 with migration/version strategy.
- [ ] Local backend starts reproducibly on clean install; CI green.
- [ ] All allowed and forbidden state transitions tested.
- [ ] Auth/authZ negative tests, network-denial tests and independent broker pass.
- [ ] Database migrations, backup/restore, worker crash, duplicate request, timeout and cancellation tested.
- [ ] Read-only diagnostic path runs with real model and real telemetry/replay, bounded and auditable.
- [ ] Detection baseline and ML evaluation documented.
- [ ] Evaluation protocol locked; primary benchmark run output and artifacts available with actual measured results.
- [ ] At least one full controlled failure-to-verified-recovery demonstration, one rejection, and one rollback or escalation demonstration.
- [ ] Recovery cannot be marked successful until functional verifier passes.
- [ ] Stale/expired/replayed approval and wrong target fail closed.
- [ ] Security scanning and software supply chain evidence recorded; critical risks and findings affecting execution/authorization closed; residual noncritical risks documented and explicitly accepted.
- [ ] No secrets or benchmark test keys available to model; exact test limits and unresolved issues documented.
- [ ] Release image and manifests pinned; cleanup, recovery runbooks and CLI usage documented.
- [ ] Provisional DevOps requirements mapping maintained; if the official rubric is available, reconcile it and document any gaps. If absent, record that formal course compliance remains unverified; rubric absence alone is not a backend gate failure.
- [ ] Project owner signs off on backend gate; only then start UI implementation.

---

## 16. Recruiter-facing evidence package

A strong hiring signal is demonstrable ownership and quantifiable engineering, not a claim that a model is smarter than GPT-5.

Release artifacts:
1. One-command reproducible setup and a short local/snapshot quickstart.
2. Architecture diagram, ADRs and threat model with trust boundaries.
3. Research protocol and result cards comparing same-model baseline vs BEDI, including negative results and CIs.
4. Real CI pipeline evidence, test suite, security checks, provenance/SBOM and versioned release.
5. Short demo: deploy healthy application, inject approved lab fault, inspect evidence, approve safe recovery, show metrics and verified transaction, demonstrate a denied or stale action.
6. Benchmark reproduction script and anonymized/redistributable result artifacts; record license and source attribution.
7. Five-minute technical walkthrough explaining tradeoffs: why local model, evidence policy, durable state, GitOps, and independent verifier.

CV bullets only after actual implementation:
- Built an evidence-driven Kubernetes AIOps platform with local ML/LLM inference, durable incident workflows, security-scoped recovery actions, and GitOps.
- Measured [actual JRA/ECR improvement] on [exact held-out benchmark and protocol], with [actual token/runtime tradeoff] versus a matched baseline.
- Verified [actual recovery rate] across [actual number and types] of controlled failures; implemented independent checks, rollback and automated security/integration tests.

Do not fill placeholders with aspiration or claim commercial use. In the university report, clearly distinguish existing libraries, research baselines and original contributions.

---

## 17. Source register

### Research papers and benchmark implementations

- **[R1]** Wang et al., *Cloud-OpsBench: A Reproducible Benchmark for Agentic Root Cause Analysis in Cloud Systems*, arXiv:2603.00468v3, revised 6 Nov 2026. Relevant: Sections 4.1–4.5, Tables 5–7. [Paper](https://arxiv.org/abs/2603.00468v3) | [Full text](https://arxiv.org/html/2603.00468v3)
- **[R2]** Cloud-OpsBench official repository, evaluation harness, tool interface and data structure. [GitHub](https://github.com/LLM4Ops/Cloud-OpsBench)
- **[R3]** Qi et al., *Can LLMs Really Recover Microservice Failures? A Recovery-Aware Evaluation of Diagnosis-to-Action Reasoning*, July 2026. [Paper](https://arxiv.org/abs/2607.04623) | [Microsoft Research](https://www.microsoft.com/en-us/research/publication/can-llms-really-recover-microservice-failures-a-recovery-aware-evaluation-of-diagnosis-to-action-reasoning/)
- **[R4]** Gong et al., *ORCA-bench: How Ready Are Language Model Agents for Oncall?*, July 2026. [Paper](https://arxiv.org/abs/2607.28545)
- **[R5]** Clark et al., *SREGym: A Live Benchmark for AI SRE Agents with High-Fidelity Failure Scenarios*, May 2026. [Paper](https://arxiv.org/abs/2605.07161) | [GitHub](https://github.com/SREGym/SREGym)
- **[R6]** Kuvshinova and Jin, *Auditable Graph-Guided Root Cause Analysis for Kubernetes Incidents*, June 2026. [Paper](https://arxiv.org/abs/2606.08590)
- **[R7]** Fu et al., *Incident-Arena: Getting agents to the last nine of reliability*, Sep 2026. [Paper](https://arxiv.org/abs/2610.00648)
- **[R8]** *SRE-Marathon: A Continuous, Change-Driven Benchmark for Autonomous Site Reliability Agents*, Sep 2026. [Paper](https://arxiv.org/abs/2609.33023)
- **[R9]** Chen, Yu and Chen, *SWEOps-Bench: Evaluating Agents for End-to-End Resolution of Software-Induced Cloud Incidents*, Nov 2026. [Paper](https://arxiv.org/abs/2611.06099)
- **[R10]** Chen et al., *AIOpsLab: A Holistic Framework for Evaluating AI Agents for Enabling Autonomous Cloud*, MLSys 2025. [Project](https://microsoft.github.io/AIOpsLab/) | [GitHub](https://github.com/microsoft/AIOpsLab)
- **[R11]** Pham et al., *RCAEval: A Benchmark for Root Cause Analysis of Microservice Systems with Telemetry Data*, WWW 2025. [Paper](https://arxiv.org/abs/2412.17015) | [GitHub](https://github.com/phamquiluan/RCAEval) | [Dataset](https://huggingface.co/datasets/phamquiluan/RCAEval)

### Official technical and security references

- **[S1]** OpenTelemetry [signals](https://opentelemetry.io/docs/concepts/signals/) and [semantic conventions](https://opentelemetry.io/docs/concepts/semantic-conventions/).
- **[S2]** Qwen official [Qwen3-4B-GGUF model card](https://huggingface.co/Qwen/Qwen3-4B-GGUF), Apache 2.0.
- **[S3]** Kubernetes [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/), CNI enforcement prerequisite.
- **[S4]** OWASP [Top 10 for Agentic Applications 2026](https://genai.owasp.org/agentic-applications-2026/).
- **[S5]** OWASP [LLM03:2026 Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/).
- **[S6]** Kubernetes [RBAC Good Practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/).
- **[S7]** Kubernetes [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/) and [Application Security Checklist](https://kubernetes.io/docs/concepts/security/application-security-checklist/).
- **[S8]** Kubernetes [API Concepts](https://kubernetes.io/docs/reference/using-api/api-concepts/), dry-run/authorization/resourceVersion semantics.
- **[S9]** GitHub [Actions secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use).
- **[S10]** GitHub [Artifact attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations).
- **[S11]** GitHub [Actions billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage).
- **[S12]** Argo CD [documentation](https://argo-cd.readthedocs.io/en/stable/).
- **[S13]** Kubernetes in Docker [kind](https://github.com/kubernetes-sigs/kind).
- **[S14]** [Chaos Mesh](https://github.com/chaos-mesh/chaos-mesh), optional fault injection.

Research references are not claims that every dataset is free for every use. Verify licences, data redistribution rights and current tool behavior when pinning software. Read new papers before updates; record date/version.

---

## 18. Phase execution, repository governance and publication protocol

### 18.1 Canonical upstream and first-run bootstrap

The exact upstream is **https://github.com/zaidbinnaveed/Resurge**. Never push to an upstream based on a similarly named project. Use the repository root in the user's project folder. If the project root already has Git metadata, do not reinitialize Git or replace the history. If the folder is not a Git repository, first inspect the directory and canonical remote, then initialize or clone in a manner that preserves local files. If the remote already contains work, inspect it and integrate safely; do not blindly initialize unrelated history or overwrite remote content.

Run safe, read-only preflight commands as appropriate to the actual environment:

```text
git rev-parse --show-toplevel
git status --short --branch
git remote -v
git branch --show-current
git log -n 5 --oneline
git ls-remote --heads https://github.com/zaidbinnaveed/Resurge.git
```

If not yet initialized, commands that require a repository may fail normally; record the condition and do not fabricate a result. Verify the authenticated push identity and remote host without exposing credentials. Prefer an existing authorized remote named origin. If origin points elsewhere, do not silently replace it or delete prior configuration; stop, inspect and request owner confirmation before changing it. If no remote exists, set origin to the canonical URL after identity and scope checks. If the canonical origin is empty and the current directory is the intended new project, initialize the intended main branch and create the P00 bootstrap commit through the normal authenticated workflow. Never use force-push to bootstrap. If the local folder and remote each have unrelated commits, pause and preserve both until the owner approves a reconciliation plan.

Document available shell, operating system/WSL options, Git, Python, package manager, Docker/Podman, Compose, kind, kubectl, Helm, network access, disk space, memory, CPU/GPU and required permissions. Record the owner-authorized provisional scope, pending rubric/deadline, solo status and actual LOW_MEMORY hardware profile. Do not wait for a new laptop or the rubric. Missing tools are not an invitation to install arbitrary packages silently; document the approved free installation path and ask for authorization where required. Classify missing future-phase tools as PENDING for that phase, not P00 blockers unless required for the actual P00 checks. If the local Git author is unset, carry out all feasible P00 work and request the owner’s confirmed commit email only when needed to commit; never invent credentials.

### 18.2 Branch, commit and push rules

| Rule | Direction |
|---|---|
| Integration branch | `main` is the canonical accepted state. Keep it buildable and reviewed. |
| Phase work | Use a focused branch such as `phase/p01-backend-foundation` based on the latest accepted upstream commit. P00 may bootstrap main directly if genuinely empty and authorized. |
| Commit scope | Logical commits with descriptive messages, tests and docs; no irrelevant reformatting, unrelated features, secrets, model weights or large artifacts. |
| Push cadence | Push the completed, validated phase to the canonical upstream before starting the next phase. Prefer a phase branch and PR into main; if direct main commits are allowed and explicitly appropriate for the solo workflow, push the tested commit to main. |
| Protected branches | If main requires a PR/review/CI, obey those rules. Open or update the PR when authorized; wait for required checks and approval. Do not change rules or merge without authorization. |
| Verification | Capture local HEAD, remote branch SHA and CI result. For PRs, record head SHA, PR URL, merge commit on main and post-merge check result. |
| Failed check | Do not call a phase accepted or move to the next. Fix, re-run and publish the corrected commit. If unavailable, mark BLOCKED or PENDING_CI/REVIEW. |
| Restore | Use reviewed revert or new corrective commit. Never force-push, reset published history, discard user changes or bypass protections. |

A normal phase publication path (illustrative commands; adjust for actual branch, existing state and authorization):

```text
# Before phase: inspect current work and fetch the verified origin.
git status --short --branch
git remote -v
git fetch origin --prune
# Create a phase branch from the accepted origin/main, if it exists.
git switch -c phase/pNN-short-name origin/main

# Implement -> phase tests -> cumulative tests -> diagnostics -> fix/retest.
# Review the actual changed files and staged patch, not git add . blindly.
git diff --check
git status --short --branch
git diff
git add <explicit-reviewed-paths>
git diff --cached --check
git diff --cached
git commit -m "feat(phase-NN): describe accepted engineering milestone"
git rev-parse HEAD
git push -u origin phase/pNN-short-name

# Verify the actual remotely published ref.
git ls-remote --heads origin refs/heads/phase/pNN-short-name
```

These commands are a procedure, not an instruction to bypass current capabilities. Do not run placeholder paths literally. Do not perform git fetch/switch/push if the environment forbids them or if another person's uncommitted work would be displaced. Avoid putting tokens into remote URLs or logs. If the remote branch advances unexpectedly, inspect and safely integrate without force; rerun tests on the exact new final tree before publishing. Use normal verified connector/CLI workflows if shell access is unavailable; do not simulate a push by saying one occurred.

**Remote acceptance sequence:**

1. Record the tested source tree and candidate SHA. Confirm no untested source changes after validation. Test report metadata may be added to the commit after source validation only if it is clearly non-executable and the changed commit still receives CI checks; if executable code/config changes, rerun affected and cumulative tests.
2. Push the local commit to the intended branch in the canonical repository. Compare exact head SHA to the remote ref. If refused, record the real error; request the minimum permission or owner action that unblocks normal publication.
3. Inspect GitHub Actions/required checks for the exact pushed SHA. A running, cancelled, skipped or absent required check is not a green check. If using a PR, require the configured reviews and merge checks; after authorized merge, verify the exact resulting main SHA and applicable post-merge CI.
4. Mark the phase remotely accepted only when the applicable required checks actually pass and the final integration commit is visible in main. If review/merge is pending, mark PUBLISHED_PENDING_REVIEW instead of moving on. For an authorized solo direct main workflow, verified main head and green required checks suffice.
5. Update the phase ledger without creating an endless self-referential commit (the published source SHA is the code checkpoint; record remote/CI verification in the next reviewed ledger-only commit or external CI/PR/check artifact referencing that SHA, then sync the ledger). If a ledger-only commit triggers required checks, verify those too. Keep checkpoint evidence distinct from later documentation SHA.

Optional checkpoint tags (for example, `phase-p01-accepted`) may be created only after verified acceptance, where authorized. Do not treat a tag or a release badge as proof of test success. Never make a fake release or public status.

### 18.3 Single definition of done for every phase

Every phase P00–P10 follows this loop; **local passing tests alone are insufficient**.

```mermaid
flowchart TD
  A[Inspect current HEAD and previous accepted checkpoints] --> B[Select next phase and freeze acceptance scope]
  B --> C[Implement smallest complete vertical slice]
  C --> D[Unit, edge-case, contract and negative tests]
  D --> E[Integrate with all accepted phases]
  E --> F[Cumulative regression, combined scenarios and diagnostics]
  F --> G{All mandatory checks passed?}
  G -- No --> H[Root-cause analysis, fix, retest]
  H --> D
  G -- Yes --> I[Review diff, evidence, docs and scope]
  I --> J[Commit and push to canonical repository]
  J --> K[Verify exact remote commit, required CI and review]
  K --> L{Accepted on main with green required checks?}
  L -- No --> M[Fix failures or report blocked/pending]
  M --> F
  L -- Yes --> N[Record checkpoint and proceed]
```

For each phase:

- **Plan:** state scope, prerequisites, files/interfaces affected, success criteria, expected tests and security risks. Check current Git state, previous accepted SHA, active branch, and unresolved issues. Record a pre-change baseline by running the applicable earlier deterministic tests; if they already fail, establish the existing defect before attributing it to new code.
- **Build:** preserve contracts, isolate privileges, ensure migrations and configuration changes are backwards compatible or documented; implement tests with the functionality; no broad speculative refactor.
- **Verify:** execute phase-specific checks, all earlier applicable suites, cross-phase interactions, cumulative end-to-end workflows, edge cases, fault and recovery scenarios applicable to the current scope. Run diagnostics before and after tests (Section 19); inspect actual error outputs rather than relying on exit codes alone.
- **Repair:** classify every failure, reproduce deterministically, identify root cause, add a regression test, implement the smallest correct fix, rerun failed tests and all cumulative gates on final code. Never suppress a legitimate failure by increasing arbitrary timeouts, broad exception catches, changing expectations or swallowing errors without evidence.
- **Review:** compare diff against requirements and prior API/schema contracts; scan staged code for secrets, debug endpoints, private data, answer keys, unsafe privileges, generated junk and accidental feature changes. Confirm documented commands are actually runnable.
- **Publish:** update phase report and ledger, commit and push using Section 18.2, verify remote and required CI/review.
- **Handoff:** capture remaining risks, observed resource limits, next phase prerequisites and reproduction instructions. Only move on when the phase is accepted, or when the owner explicitly revises scope in a tracked decision without mislabeling skipped checks as pass.

### 18.4 Phase ledger, diagnostic reports and machine-readable evidence

Create the following lightweight repository artifacts during P00/P01. Reports containing potentially sensitive logs remain local or sanitized before committing to the public repository.

```text
docs/implementation/
  PHASE_STATUS.md                  # P00–P10 ledger, statuses, SHA/PR/check links
  CHANGELOG.md                     # phase changes and contract compatibility
  HANDOFF.md                       # next steps, blockers, environment assumptions
  phases/
    P00-bootstrap.md
    P01-backend-foundation.md
    ...
    P10-release.md
  diagnostics/
    P00-summary.md                 # redacted, evidence-based summary
    P01-summary.md
    ...
  decisions/                       # optional extra implementation ADRs
research/
  manifests/                       # frozen, versioned experiment configuration
  reports/                         # selected redistributable results
artifacts/                         # ignored; local raw test/diagnostic/benchmark logs
```

Allowed statuses: NOT_STARTED, IN_PROGRESS, FAILED, BLOCKED, LOCAL_VALIDATED, PUBLISHED_PENDING_CI, PUBLISHED_PENDING_REVIEW, ACCEPTED. Skipped or unexecuted tests are recorded as NOT_RUN or BLOCKED, never PASS; a waived optional check needs documented justification. Required checks cannot be waived silently; owner must explicitly approve a scope change, and the phase report must distinguish that from a passed check.

Every phase report MUST include:

| Field | Evidence required |
|---|---|
| Phase ID, date, agent, environment | Actual identity/context, timestamps, tool versions |
| Prerequisites | Previous accepted SHA(s), baseline suite status |
| Scope, features, files and interfaces | Actual changes, API/migration compatibility impact |
| Test matrix | Every required suite, commands, exit status, actual passed/failed/skipped counts, duration, artifact path |
| Combined workflows | Which prior phase(s) were integrated, end-to-end scenarios and observed result |
| Diagnostics | Health, errors/warnings, runtime/dependency/infra status, resource measurements, before/after state |
| Security | Negative tests, scans, authorization and evidence boundaries, residual risks |
| Research | Dataset/model/scorer versions, actual measured results, or explicit not applicable with reason |
| Root-cause fixes | Observed failures, reproducer, corrective change, regression test and rerun evidence |
| Publication | Tested source SHA, branch, remote SHA, PR and CI/check status; merge SHA when applicable |
| Gate and handoff | Acceptance status, limitations, remaining blockers, next phase |

A compact machine-readable test artifact should track suite ID, command, start/end time, exit code, status, counts, evidence file and source/config hash. Do not invent an exit code if a command never ran. Put actual full outputs in an ignored artifacts directory or CI artifacts; commit small sanitized summaries that allow independent replication. If the agent cannot inspect remote checks, record that and leave PUBLISHED_PENDING_CI.

---

## 19. Cumulative testing and diagnostic operating procedure

### 19.1 Coverage matrix and escalating test suites

Tests are added incrementally, not discarded after the phase that introduced them. The final pipeline exercises the entire integrated product, including valid and invalid paths. Each phase must run **all prior applicable required suites on its current code** along with new ones. In expensive environments, a bounded deterministic smoke subset runs at each phase, while full real-model/chaos/performance experiments run at their declared phase gates. The subset must be predeclared, representative and supplemented by full final gates; do not silently replace full required tests with smoke tests.

| Suite family | Starts in | Must remain in later applicable gates |
|---|---|---|
| Repository/lockfile/formatting/typing/secret scan | P00 | P00–P10 |
| Domain, API contracts, migrations, durable queues, authorization | P01 | P01–P10 |
| Model timeout/schema, replay adapter, official evaluator parity/no-leak | P02 | P02–P10 |
| Live workload, kind, telemetry correlation, RBAC/CNI denial | P03 | P03–P10 |
| Fault/reset oracle, ML feature/detection evaluation | P04 | P04–P10 |
| Evidence graph, candidate ranking, budget/abstention, BEDI/ablation | P05 | P05–P10 |
| Approval, scoped executor, GitOps, verifier, rollback and crash reconciliation | P06 | P06–P10 |
| Locked research protocol, adversarial, performance and experiment artifact integrity | P07 | P07–P10; final full evaluation only when relevant code/config changes |
| Clean-install, backup/restore, recovery drill, image and deployment provenance | P08 | P08–P10 |
| Frontend contract, accessibility, real integrated workflows, browser/UX testing | P09 | P09–P10 |
| Clean release reproduction, final demo, docs, CI and artifact audit | P10 | Final release gate |

For every phase, run test classes appropriate to its changes: positive/negative unit; malformed/empty/boundary input; contract and API schemas; property-based invariants (e.g. no unauthorized execution); persistence and migration tests; service-to-service integration; end-to-end workflow; regression; security; resilience; performance/resource limits. Add a test for each fixed regression.

### 19.2 Combined scenarios, not isolated modules

A component passing its own tests does NOT prove that the overall system works. Test phase Pn together with P00 through P(n-1), including critical cross-phase interactions, API and storage compatibility, realistic events, failures at dependency boundaries and shared state. Use risk-driven pairwise coverage where the full Cartesian product would be excessive; cover every safety-critical combination explicitly.

Cumulative journey examples (run once dependencies exist and retain them):

1. **P01+P02:** authenticated incident creation -> persisted job -> real local model/replay read tools -> stored evidence -> valid/invalid diagnosis -> audit record; kill/restart worker, duplicate request, model timeout, invalid schema, no benchmark leakage.
2. **P01–P03:** deploy synthetic service -> correlated telemetry -> authorized incident -> worker investigation through read-only adapter. Break telemetry or service availability; incorrect namespace and attempted mutation must fail; no corrupt state or false diagnosis.
3. **P01–P04:** controlled seeded fault -> observable degradation -> ML detector -> deduplicated incident -> diagnosis queue; healthy/noisy/late/missing telemetry and repeated alerts do not fabricate incidents. Reset to known healthy state.
4. **P01–P05:** detection -> bounded evidence graph and BEDI -> supporting/refuting observations -> typed diagnosis or abstention -> persisted trace and evaluation; malformed model output, conflicting evidence, exhausted budget and unknown fault have defined terminal outcomes.
5. **P01–P06:** fault -> alert -> diagnosis -> constrained proposal -> independent preflight/staging -> explicit approval -> revision revalidation -> GitOps recovery -> functional verifier -> RECOVERED or approved revert/ESCALATED. Run denial, stale approval, duplicate job, timeout during execution, failed verification and failed rollback variants. Verify actual side effects, not just API messages.
6. **P01–P07:** repeat the integrated recovery workflow while benchmark runs and adversarial tests are isolated from live mutation paths. Confirm evaluator answer keys and test injector metadata are unavailable to the diagnosis agent; compare measured results using the same protocol.
7. **P01–P08:** start from a clean install, run all accepted workflows, simulate worker/store/model loss, restore state, rerun and reconcile identities; verify CI-built images and IaC match documented versions.
8. **P01–P09:** frontend uses real APIs and displays truthful backend status, evidence, approval restrictions, failure and rollback; users cannot bypass authorization via hidden routes, stale browser state or client-side manipulation.
9. **P00–P10:** reproduce from clean clone and release artifacts, run all gates and full demonstrations with a healthy case, recoverable fault, denied action, rollback/escalation, and documented benchmark replay; verify final state and cleanup.

### 19.3 Diagnostic checks at the beginning and end of each phase

Diagnostics are mandatory, not just a test count. Capture real observations, identify warnings, and record remediation or a documented non-blocking reason. Run only commands that apply to the installed stack; never present unavailable tooling as executed.

| Diagnostic category | Examples of what to inspect |
|---|---|
| Git and source integrity | Correct repository/branch/SHA; staged diff, whitespace errors, merge conflicts, unexpected files, lockfile drift, uncommitted user work |
| Runtime and dependencies | Python/package lock consistency, import errors, supported dependency versions, Docker engine/Compose health, CPU/RAM/disk and build cache |
| Backend and persistence | Readiness/liveness, API responses and OpenAPI schema, DB connectivity/current migration revision, transactional integrity, queue depth and expired leases, audit log and duplicate records |
| Model and replay | Model/process availability, checksum/context settings, valid structured response rate, timeout/error behavior, tool-call counts, tokens, latency, evaluator version/parity and data access restrictions |
| Kubernetes and observability | Verified disposable context, nodes/pods/rollouts/events, allowed namespace resource status, image digests, telemetry scrape and trace correlation, actual network/RBAC denial, orphaned test resources |
| ML | Data quality and missingness, label/split integrity, reproducible features, model checksum, baseline/calibration metrics and no leakage |
| Security | Dependency/container/secret scans, exact policy decision, scope/approval/digest checks, unauthorized effect count, redaction and sensitive-data review |
| Resilience and performance | Timeouts, retries, concurrency, state reconciliation, memory/disk consumption, request latency, cleanup and rollback behavior |
| Publication | Exact remote SHA, CI execution status, test artifacts, documentation claims, open required review or failed checks |

Suggested Linux/WSL or equivalent commands (adapt to real project commands installed and verified; capture exit codes and redacted results):

```text
git status --short --branch
git diff --check
git diff --cached --check
python --version
python -m pip check
docker version
docker compose config --quiet
docker compose ps
docker system df
kubectl config current-context
kubectl get nodes
kubectl -n <authorized-lab-namespace> get pods,deploy,svc
kubectl -n <authorized-lab-namespace> get events --sort-by=.metadata.creationTimestamp
kubectl auth can-i <verb> <allowed-resource> --namespace=<authorized-lab-namespace>
# Plus actual denied requests under each real scoped test identity;
# auth can-i alone does not prove a broker/admission/network policy is enforced.
# Use exact project health/status endpoints and dependency-specific checks.
```

Never emit raw secrets, unredacted kubeconfigs, tokens or sensitive dumps. Observe only explicitly allowed lab namespaces, and confirm target context before any operation with side effects. Do not delete unrelated containers, images or user data as a cleanup shortcut. Never run generic privileged scans or fault injection against an external environment.

### 19.4 CI and local verification commands: required engineering deliverables

Create stable cross-platform or WSL-supported entry points incrementally. Commands below are intended interfaces, not claims of existing implementations. Document exact prerequisites and expected behavior. A command must fail nonzero on a mandatory check failure; do not use unconditional success flags or empty test stubs.

| Entry point | Responsibility |
|---|---|
| `make bootstrap` | Install locked dependencies/configure approved local environment |
| `make test` | Fast cumulative deterministic tests for all implemented modules |
| `make test-integration` | Real supported dependencies and inter-module contracts |
| `make test-e2e` | Accepted integrated scenarios in disposable lab or replay |
| `make test-security` | Negative policy/auth, injection resilience, actual RBAC/CNI and scans as applicable |
| `make diagnose` | Safe diagnostics, versions, health, resource usage, redacted warnings and report |
| `make verify-phase PHASE=Pnn` | Phase-specific suite plus cumulative gates; collect evidence |
| `make evaluate-smoke` | Bounded real local-model/official benchmark smoke |
| `make evaluate` | Frozen research protocol, reproducible metrics and complete artifact manifest |
| `make lab-up / make lab-down` | Reproducible isolated environment and scoped cleanup |
| `make verify-release` | Comprehensive final integration, security, reproduction and release evidence |

Prefer a Python orchestration script under `scripts/` with thin platform-specific wrappers if Make is not installed. Use explicit test markers, but ensure the cumulative gate cannot omit mandatory suites. Fake models and simulated fixtures supplement real integrations; label them in the reports. CI may delegate resource-heavy local checks to a documented trusted runner or independently verified local run; do not claim the hosted pipeline executed them. Keep required checks tied to the actual code SHA.

---

## 20. Detailed phase-by-phase acceptance and integration gates

The following gates supplement, and do not replace, technical Sections 0–17. For **each** phase, apply the entire execution, diagnostics, documentation and publication protocol in Sections 18–19 before proceeding. The dates in Section 11 are estimates, not instructions to skip quality.

### P00 — Repository bootstrap, research, architecture and project governance

**Deliver:** canonical repo verification; safe initialization if required; root README, masterplan, LICENSE decision, SECURITY.md, .gitignore, initial architecture and threat-model ADRs, provisional course requirement map (official rubric/deadline pending), phase ledger, minimal executable CI workflow and CI policy, environment manifest with LOW_MEMORY profile, owner-authorized provisional project scope and benchmark protocol draft. Establish test/diagnostic conventions. P00 MUST begin without waiting for the rubric or upgraded laptop. Do not implement live writes or frontend.

**Verify:** repository identity and clean/non-conflicting initial state; validate plan links and referenced source versions; verify ignore rules reject secrets, model weights and raw artifacts; confirm required permissions/tool feasibility; run initial lint/format/secret checks and any existing tests; validate README instructions. Edge cases: empty remote, existing commits, conflicting local origin, untracked user data, blocked authentication.

**Diagnose:** Git status and remote ref, default branch, local versions, host RAM/disk/CPU, permission constraints, proposed dependencies, licensing and free-resource risk. Record current 7.87 GiB usable RAM and absent future-phase tooling without treating it as a P00 blocker. **Exit:** bootstrap checkpoint pushed and verified, required bootstrap CI green, architecture and provisional scope recorded, and conventional DevOps requirements mapped with official rubric/deadline PENDING. The unavailable rubric, unconfirmed deadline and future laptop are not blockers to P00 acceptance or P01 start. If no remote access or a real mandatory P00 check fails, stop with BLOCKED rather than inventing a push or a pass.

### P01 — Backend foundation, persistence and API

**Deliver:** modular Python package, locked dependencies, typed domain entities/state machine, API v1 and OpenAPI, PostgreSQL schema/migrations, durable worker jobs/leases, transaction and audit rules, bootstrap auth and role checks, deterministic fake diagnostic adapter, CLI, Compose and initial CI.

**Verify:** every allowed/forbidden transition; schema invalid/empty/boundary payloads; auth 401/403, scope mismatch, audit redaction, pagination; migration empty-db and supported upgrade/restore; transactional failure, duplicate idempotency key with changed payload, expired lease, concurrent claim, crash restart, cancellation and stale worker fencing. Integrate API -> DB -> queue -> fake worker -> evidence -> audit. Every P00 check retained.

**Diagnose:** process liveness/readiness, DB revision and connection errors, worker heartbeat/lease counters, queue state, actual OpenAPI output, runtime logs, dependency health and memory. **Exit:** clean start, passing P00+P01 suites, reproducible incident lifecycle and safe crash recovery, no K8s mutations, published checkpoint.

### P02 — Local model, replay adapter and benchmark foundation

**Deliver:** model gateway with quantized local runtime, strict output validation, timeout/token/step limits, versioned tool schemas, Cloud-OpsBench adapter pinned to source/evaluator version, independent evaluator process, development smoke IDs, versioned experiment manifest and isolated artifact handling.

**Verify:** real local inference smoke; valid and malformed responses, unavailable model, timeout, exhausted budget, invalid/unknown tool, deterministic error contract, no secret/answer-key exposure. Official scorer parity on controlled cases; manifest/hash and run reproducibility. Integrate P01 persisted incident -> queued replay diagnosis -> evidence -> score -> audit, including restart and repeated runs. Run full P00/P01 tests alongside P02.

**Diagnose:** runtime/model checksum and version, context length, CPU/RAM usage, response latency, token and tool-call counts, sample schema validation, benchmark availability, no-leak audit and evaluator error rate. **Exit:** real offline smoke with measured output and limitation disclosure; no live cluster write access; published checkpoint.

### P03 — Kubernetes lab and observability

**Deliver:** minimal synthetic microservices, scoped disposable kind cluster, IaC/Helm or Kustomize, instrumented OTel traces, metrics and structured logs, load generator, bounded read-only telemetry adapter, service dependency graph input, separate lab identities and enforced CNI network policies, basic GitOps deployment.

**Verify:** clean deployment and healthy functional transactions; service readiness and actual traces-to-logs/metrics correlation; re-deploy and scoped cleanup; missing/late/malformed telemetry, unavailable service, query limits, namespace denial, read-only agent identity, actual deny of disallowed write and network path. Integrate P01/P02 diagnostics with live evidence, prove the replay mode stays read-only and separate. Retain earlier suites.

**Diagnose:** confirm disposable kube context; resources, readiness, rollout, events, scrape targets, trace/log correlation, image digests, resource limits, denied actual network/RBAC requests, orphaned pods/namespaces, CPU/RAM/disk. **Exit:** reproducible healthy local deployment and bounded real telemetry investigation; prior backend/replay still green; published checkpoint.

### P04 — Controlled faults, data pipeline and ML detection

**Deliver:** explicit fault fixtures/injector isolated from the agent, functional health oracles, seeded normal/fault telemetry, feature schema, fixed-threshold baseline, Isolation Forest (or justified lightweight alternative), evaluation and versioned model artifacts.

**Verify:** healthy baseline no bogus intervention; controlled outage, misconfiguration, memory/resource stress, latency using safe lab fixtures; missing/stale/outlier telemetry, no false label leakage, same incident split grouping, repeatable seeds, feature/scaler fit on training only, model save/load safety, reset cleanly. Integrate live fault -> telemetry -> ML alert -> deduplicated P01 incident + P02/P03 investigation; multiple alerts, noisy workload and detector timeout. Retain prior tests.

**Diagnose:** trace/metric sample coverage, labels/split counts, class balance, missingness, anomaly thresholds, measured false alarms and detection delay, model artifact hash, lab restoration and resource costs. **Exit:** real baseline and holdout detection results, successful controlled reset, evidence-backed combined workflow; published checkpoint.

### P05 — BEDI diagnostic policy, graph and evidence completeness

**Deliver:** graph domain model, deterministic troubleshooting baseline, calibrated candidate scoring, budgeted action selection, evidence support/contradiction validation, abstention, typed diagnosis and auditable trajectory. Implement staged ablations; freeze development/test protocol before confirmatory evaluation.

**Verify:** graph nodes/edges/provenance, cycle/disconnected/missing data, invalid observation ID, zero/negative cost handling, ties, contradictory evidence, duplicate tools, budget boundary, timeout, unknown fault and confidence abstention. Compare same-model baseline and BEDI on predeclared development smoke; no evaluator keys in agent. Integrate P01–P04 incident detection -> graph -> local model/tool selection -> persisted audit + official replay scoring; live and replay adapters compatible. All preceding suites retained.

**Diagnose:** invalid/repeated calls, budget totals, tokens, actual latency/memory, graph completeness and evidence quality, model response validation, calibration and dev results. **Exit:** measured development baselines and documented research algorithm, reproducible bounded behavior, no claims of held-out victory; published checkpoint.

### P06 — Approval, constrained remediation, independent verification and rollback

**Deliver:** server-side proposal schema and digest, scope validation, independent approval broker, expiring single-use approvals, explicit action catalog, isolated staging, scoped executor, GitOps reconciliation, independent functional verifier, rollback/escalation and emergency stop.

**Verify:** typed valid proposal and denial matrix; malformed/unknown action, forbidden target, forged/expired/replayed approval, approval substitution, changed revision/UID, conflicting concurrent proposals, unauthorized identities, prompt-injected logs, model tool misuse, policy/admission rejection, resource lock/fencing, timeout after external mutation, crash in every write boundary, partial/unknown execution, failed verifier and failed rollback. Validate actual state and functional requests, not just returned status. End-to-end P01–P06 positive recovery and explicit negative/revert path. No unapproved external mutation. All earlier tests retained.

**Diagnose:** approvals and action digest, broker decision logs, scoped identities, target/desired commit, dry-run/staging outcome, executor credentials exposure review, GitOps sync and drift, SLI/functional verification window, rollback outcome, duplicate side effect count, cleanup. **Exit:** independently verified safe recovery and failed/rejected/rollback or escalation demonstrations, zero unauthorized effects in the defined suite, prior modules green; published checkpoint.

### P07 — Confirmatory research, security and resilience experiments

**Deliver:** locked held-out protocol, model/agent/evaluator/dataset digests, complete raw result manifests, paired baseline/ablation results, confidence intervals where applicable, error/cost analysis, live-lab recovery and safety results, severe failure scenarios and performance measurements.

**Verify:** independent scorer parity; no leak or tuning against test labels; same tools/model/config/budgets/cases and denominators; failed/abstained/timeouts included; all primary scripts reproducible; real adversarial tests, concurrent jobs, model outage, stale telemetry, policy and auth misuse, resource exhaustion, interrupted writes, rollback failure. Confirm replay never has write access. Rerun P00–P06 deterministic cumulative suites and full integrated lab cases; compare regressions without changing frozen protocol to chase success.

**Diagnose:** benchmark case/seed completeness, recorded resource usage and tokens, discrepancy audit, output hash and error logs, latency distributions, coverage and negative-security outcomes; isolate expensive workloads. **Exit:** actual research evidence (positive or negative), redacted incident results, no unresolved mandatory safety failure, reproducible experiment and checkpoint pushed. A missed performance aspiration is reported honestly, not treated as benchmark victory.

### P08 — Backend release hardening and frontend authorization gate

**Deliver:** corrected defects, documented API v1, version/migration strategy, IaC/deployment reproducibility, CI security gates, backup/restore drill, recovery runbooks, artifact digest/SBOM/provenance, threat model review and Section 15 checklist with owner sign-off.

**Verify:** new clean clone/environment, fresh install, migrations and supported restoration, all earlier cumulative unit/contract/integration/live/e2e/resilience/security tests, actual model/replay smoke and research artifact integrity; restart and restore, repeat controlled positive/negative recovery, verify rollback and no duplicate side effects. Repeat full benchmark evaluation when relevant diagnostic behavior/model/prompt/config changes; otherwise validate frozen artifact provenance and document why it remains applicable.

**Diagnose:** all dependency/runtime health, CI build and image provenance, resource bounds, known vulnerabilities, auth/network policy tests, data backup/restore integrity, unresolved issues, cleanup, docs commands. **Exit:** independently demonstrable backend, actual passed mandatory checklist, owner acceptance and remote checkpoint. **Do not commence P09 until the owner approves Section 15.**

### P09 — Frontend and product integration (only after P08 approval)

**Deliver:** professional, accessible dashboard consuming actual versioned API endpoints; cluster/incident view, evidence timeline, proposal/approval UI where supported, truthful execution/verification states, meaningful loading/error/empty states, no duplicate business/security logic in browser. Do not add fake numbers or replace functioning backend contracts for convenience.

**Verify:** endpoint/schema integration against actual backend; loading, empty, malformed/error, permission denied, expired approval, slow/failed requests, cancellation/recovery/rollback states, responsive layout, keyboard/accessibility, browser console/network errors. Test real user paths from healthy workload to fault detection and verified recovery; client manipulation must not bypass server policy. Rerun backend cumulative P00–P08 gates, including API and security tests. Test build and local full-stack setup.

**Diagnose:** frontend build/imports, browser console and network, API health and mismatch, auth/session state, version compatibility and UI error handling; inspect every critical screen at desktop/mobile viewport. **Exit:** real full-stack product, no broken backend or fake functionality, published checkpoint.

### P10 — End-to-end release, research package and presentation readiness

**Deliver:** final public repository, consistent README/quickstart, architecture/security docs, actual benchmark report, sanitized test/reproduction evidence, limitations, release artifact/version, recorded demo, provisional DevOps mapping (reconciled with the official rubric if supplied, otherwise clearly marked unverified) and 2027 backlog.

**Verify:** clean clone of exact candidate source, installation and launch under documented prerequisites; cumulative all phase suites; real model/replay smoke; verify research figures/denominators and reproduce representative results; run full live integrated demo (healthy, recoverable failure, denied action, failed verification and rollback/escalation), independent recovery and reset checks; regression and browser tests; scans, artifact digest/attestation where available, no secrets/copyright/license breaches. Verify release file and links, final remote branch and required CI. Test documentation commands independently; distinguish real vs simulated fixtures and actual results vs proposed targets.

**Diagnose:** complete system health, resource and timing profile, actual diagnostics/report links, CI logs, reproducibility, open vulnerabilities and limitations, cleanup and remote release identity. **Exit:** verified accepted final commit on main and all required checks green. If a release cannot be reproduced, do not publish it as final until diagnosed and fixed.

### 20.1 Escalation and truthful completion examples

- **The official rubric or deadline is unavailable:** this is an authorized planning assumption, not a P00 blocker. Record it as PENDING, use the provisional scope and advance only after the real phase checks and publication gate pass.
- **The laptop upgrade has not arrived:** continue feasible tasks under LOW_MEMORY; do not delay P00/P01 for anticipated hardware. When a later mandatory real-world test cannot run within measured limits, report that specific resource blocker and preserve the last accepted checkpoint.

- **A pytest suite passes but Kubernetes is unavailable:** backend unit checks may pass, but required live integration is BLOCKED, not passed. Record prerequisite and stop before accepting the phase.
- **A phase branch is pushed but GitHub Actions fails:** mark PUBLISHED_PENDING_CI or FAILED, repair the actual failure and rerun/republish. Do not start the next phase because git push succeeded.
- **A PR is green but requires review:** mark PUBLISHED_PENDING_REVIEW; wait for owner approval and merged main verification.
- **Research score is below target:** report the actual score and confidence interval; investigate ablations and errors, do not change the locked evaluation or claim state of the art. The project can still pass engineering quality gates and present negative research findings honestly.
- **Unknown external write outcome:** freeze target, reconcile real state and escalate. Never blindly retry a potentially applied action or mark recovered without functional verification.
- **Existing code or remote history changes:** preserve work, re-inspect, reconcile safely and repeat relevant checks on actual final source. No destructive reset or forced push.
- **A new framework/paper appears in 2027:** record it in related work and evaluate relevance in a new ADR/phase. Do not derail current accepted contracts or overwrite reproducible historical baselines.

**Owner communication:** At each phase boundary, deliver a concise but evidence-rich report: what was built, which tests ran and actual outcomes, what prior phases were integrated, diagnostics and fixes, residual risks, commit/remote/CI evidence, and the next phase or blocker. Report any testing limitation or owner decision explicitly. Do not claim an external Git action, review, diagnostic, security test or experiment that was never performed.

---


## Final engineering principle

**Do not optimize for a beautiful screen, number of integrations, or impressive claims. Optimize for evidence, reliability, repeatability, constrained authority, and independently verified outcomes.**

The owner has confirmed this is a solo project and the initial machine reports 7.87 GiB usable RAM. A better laptop is expected soon, but its specifications and timing are not verified. The official rubric and deadline remain pending; P00 and subsequent feasible engineering under the provisional scope are authorized to proceed without waiting for them. No experiment results have been obtained. Adjust scope and resource profiles rather than compromising safety or research integrity.
