# LEARN-02 | 2026-12-29 | Protocol before scoring

Parent [LEARN-01](../learn-01/results.md) at c4eb0fc53a4887f79c2db9ce97557666a18d875a. Hypothesis: separating service rank from mechanism classification and adding relative temporal features reduces memory bias under application shift. No promotion to runtime. No protected confirmation, inference credentials, external actions or LLM. One worker, one fixed model grid plus deterministic repeat. Stop after these contrasts. Retire Train Ticket after scoring. No further tuning on that cohort.

## Cohorts

Use the original [RCAEval RE1](https://zenodo.org/records/14590730) archives from LEARN-01 and the [Train Ticket conversion](https://huggingface.co/datasets/phamquiluan/RCAEval/tree/8b6c06a7a15bcecdbf70b611a13b789c5925dc17) pinned by individual file SHA-256. Each group has five public repetitions of a target service and mechanism. No correlated windows counted separately.

* Train on OB ad, cart and checkout plus SS carts, catalogue and orders (150).
* Select on OB currency and SS payment (50). Fit a sigmoid for each arm on OB productcatalog and SS user (50), separate from selection. These are held out from new training but historically exposed. Neither system provides fresh independent evidence.
* Validate on TT only (125). All systems share the RE1 research design. One unseen application cannot demonstrate broad generalization.
* A separate hosted engineering batch at 541771524f2290cf65e824661340da4367b3d8cb exercises simultaneous blocked rollouts with one healthy control. Keep one correlated batch, no fusion with RE1, no training labels inferred from missing events. The CI switch is disabled again after this batch.

## Locked design

Aligned 60 samples around the capture midpoint, ten seconds apart. No injection files. CPU, memory, latency, error and workload are proxies. Quantiles and units may differ. Treat working set and latency as gauges. Only difference CPU, error and load series showing at least ten increases and at most one decrease. Drop negative intervals. Compare against unchanged levels and forced differencing. This rule tests a hypothesis and cannot establish true instrument semantics. Compare median/MAD with mean/SD. Include signed temporal statistics, peer and workload contrasts, missing fractions. Service names index observations only. Check source hashes, aligned duplicates, disjoint target owners and cross-split time overlap. Missing candidate counts as failure.

Compare frozen LEARN-01 pair weights and direct anomaly on the same aligned schema. This is a port, not the historical evaluation. Two-stage component classifier then mechanism classifier trained on known faulty components, plus pairwise component differences. Fixed hyperparameters in scripts/learn02.py, seed 702. Select by full-fit development joint accuracy, source order for ties. Curves use first one, three and five repetitions per group and score the full training pool and dev. The smaller training-pool points include untrained repeats. No validation feedback into fitting.

Primary endpoint is exact service and mechanism accuracy on all TT cases. Require at least ten points over the stronger legacy or anomaly comparator and positive lower 95% paired percentile bound (4000 service-mechanism cluster resamples). Also report every alternative. Secondary analyses include oracle mechanism, confusion, top-k, calibration and fractional-tie risk at 25, 63 and 100 cases. The hybrid reranks only legacy top five by the product of component and mechanism probabilities. The simulated adaptive policy starts with CPU and memory on the same inventory and requests three more channel groups below 0.8 maximum mechanism probability. Counts are channel groups, not actual Kubernetes calls. Do not infer closure, remediation safety or official benchmark scores.

## Reproduction

Use Python 3.12 with the existing dev environment and an isolated directory on PYTHONPATH for the research packages. No production dependency changes. Place both original zip files under artifacts as in LEARN-01. Run from repository root.

    python scripts/learn02_fetch.py
    python scripts/learn02_data.py
    python -m pytest -q scripts/learn02_checks.py
    python scripts/learn02.py

The public manifest identifies source members and aligned grids. Cache and models are local. No executable model serialization required.
