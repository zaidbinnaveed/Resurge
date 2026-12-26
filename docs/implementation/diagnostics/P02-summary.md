# P02 diagnostics | 2026-12-26

## Machine and preparation

Windows 10 Pro, Intel i7-8550U, 7.87 GiB usable, 2353460 KiB available and 78125236224 bytes free on C after stopping the earlier test DB. Used managed CPython 3.12.16 with uv 0.14.0, PostgreSQL 16.2 on loopback and one CPU inference at a time. Python dependency checks and uv audit --locked for Windows and Linux passed. The experimental audit reported no known vulnerability or adverse status across 42 packages. This does not assess native binaries or guarantee security.

The pinned Windows llama.cpp build exited with missing dependency status -1073741515. Automatic review denied loading unrelated application libraries. Instead verified the dedicated msvc_runtime 14.51.36231 cp312 win_amd64 wheel SHA-256 89f70d1a37bb64164cdb09d02dd82d6b1400e1310be2995b4ed5a9f23efe2222 and Microsoft Authenticode signatures. Used application-local msvcp140.dll, vcruntime140.dll and vcruntime140_1.dll. Verified runtime archive, executable, tokenizer and GGUF digests. No global install. Do not publish the binaries.

## Failures and corrections

- Windows sandbox denied access to temporary test folders. Reproduced in pytest and the independent evaluator. Reran using ignored project TMPDIR and reviewed filesystem permissions. Four initial gateway tests passed and the empty prediction control scored zero.
- A real completion contained a trailing runtime marker. Strict JSON rejected it. Strip only the exact terminal marker. A regression test rejects additional text.
- Initial integrated developer probe used a category-specific prompt. Removed the category hint before recording final results. Keep the original ignored run 1e9470368a9940bea035bd16b6089309 separate.
- ReAct development profile v1 used 4096 tokens. Boutique reached two tool calls without submission. TrainTicket required 4672 input tokens at step one and 4681 on error history. Both were rejected before inference. Exit 1, recorded in artifacts/react-45a5604957294902bff95795154e32d3.jsonl. Profile v2 increased ReAct context to 6144 only after measuring 2832412672 available bytes. The 192 generation limit, two steps and 150 s per invocation remained unchanged. The original 2048 integrated profile is separate. No held-out cases were involved.

## Scorer

Python isolated-mode checks on both preselected development cases exercised four outcome combinations each. All eight matched component, fault and joint credit. Empty trajectories received zero evidence closure. Score ingestion was checked against the pinned official primitives. The two developer snapshots cannot establish benchmark accuracy or model superiority.

## Local final checks

On the P02 executable tree staged before this summary (4876175a9aaf4c685611aa23acee29887fa39841), bash scripts/verify.sh passed 37 checks in 2 s. uv lock --check and uv pip check passed. Ruff formatting and lint passed for 22 files. Strict mypy passed for 8 modules. pytest -W error with branch coverage passed all 25 tests in 9.28 seconds with no failures or skips. Domain coverage 46/46 statements and 14/14 branches. CLI smoke succeeded. Exit 0. Local reports in artifacts/P00.json and artifacts/p02.xml.

### Structured replay

The two runs from python scripts/verify_replay.py returned identical prompt and trace hashes, token counts and official metrics across repetitions. Exit 0. Eight scorer controls passed. Database audit and evidence IDs matched both observations per run. See artifacts/verify-7e67203501cb46f99ea3c66d4d86a8f6.json for run paths and checksums. Latency is measured completion time. CPU seconds are sampled process time. Generation counts use llama.cpp eval runs plus the sampled first token.

| Case | Input / output tokens | Seconds, first / repeat | CPU s, first / repeat | Highest process working set (bytes) | JRA | ECR |
|---|---|---|---|---|---|---|
| d14 | 99 / 25 | 3.079 / 3.053 | 4.92 / 4.70 | 958443520 | 0 | 0 |
| d22 | 87 / 26 | 2.981 / 3.044 | 4.56 / 4.89 | 958033920 | 0 | 1 |

Lowest sampled available host memory was 1795678208 bytes. Both predictions missed the faulty component and fault type. The d22 evidence score demonstrates that gathering evidence alone does not ensure correct interpretation.

### ReAct probe

Python scripts/react_smoke.py profile v2 finished with exit 0. Both cases exhausted the two-step budget without submitting. Each repeated a dependency query, giving RAR 0.5, JRA 0 and ECR 0. No invalid tool actions. d14 input tokens 3791 and 3891, generation 69 and 69, calls 102.672 and 111.469 s. d22 input 4672 and 4790, generation 68 and 69, calls 116.062 and 128.329 s. Observed process high-water sample 1453481984 bytes. See artifacts/react-09a69ef14113427da5e7bc014ca77654.jsonl. This probe used a larger context than the structured path. It establishes real execution and baseline limitations only. No claim about the matched study.
