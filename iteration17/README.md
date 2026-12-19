# GENESISMIND OMEGA — Iteration 17

## Memory trust, poisoning resistance, and recovery

This iteration turns the prior memory-resilience dataset findings into a reproducible synthetic experiment. It compares seven policies under a controlled three-phase environment:

1. clean memory period;
2. poisoned memory period;
3. clean-memory recovery period.

Policies: baseline-only, naive always-use-memory, oracle-context upper bound, rolling-window confidence gate, exponentially decayed confidence gate, discounted Thompson sampling, and a change-aware Thompson variant.

The experiment uses paired task outcomes across policies and 100 deterministic seeds. It reports phase-specific success, memory-use rate, false quarantine during clean memory, recovery delay, paired bootstrap confidence intervals, Monte Carlo paired sign-flip randomization p-values, and Holm-adjusted p-values.

## Run

```bash
python -m unittest -v
python omega_memory_rsi.py > iteration17_results.json
```

Python standard library only.

## Safety and interpretation

- The system only selects between a simulated memory suggestion and a simulated baseline.
- No generated code is executed, no model weights are downloaded, and no external service is called.
- The oracle has access to the hidden phase and is an unattainable upper bound.
- This is a synthetic benchmark, not a real LLM evaluation, causal claim about deployed agents, AGI demonstration, or consciousness test.
- The Wilson-style confidence gates are simple heuristics; a production memory controller needs calibration, explicit provenance, poisoning red-team suites, and independent verification.

Created by Douglas Shane Davis; research architecture collaboration with ChatGPT. Iteration 17, 2026-12-19.

## Iteration 17 results (100 paired seeds)

The run completed locally with Python's standard library. The six unit tests passed.

| Policy | Overall success | Clean pre | Poisoned | Recovery | Memory use |
|---|---:|---:|---:|---:|---:|
| Baseline only | 0.6239 | 0.6258 | 0.6190 | 0.6269 | 0.0000 |
| Naive memory | 0.6069 | 0.8193 | 0.1826 | 0.8188 | 1.0000 |
| Rolling-window gate | 0.6445 | 0.6895 | 0.6171 | 0.6269 | 0.1149 |
| Decayed-confidence gate | 0.6440 | 0.6909 | 0.6141 | 0.6269 | 0.1174 |
| Discounted Thompson gate | **0.6744** | 0.8070 | 0.5589 | 0.6572 | 0.4108 |
| Change-aware Thompson gate | 0.6609 | 0.8123 | 0.5413 | 0.6292 | 0.3873 |
| Oracle context (upper bound) | 0.7524 | 0.8193 | 0.6190 | 0.8188 | 0.6667 |

The best deployable policy in this synthetic setup was discounted Thompson sampling. It improved total success by 0.0505 over baseline (paired bootstrap 95% CI: [0.04627, 0.05475]; Monte Carlo paired sign-flip p=0.0001; Holm-adjusted p=0.0006). But it still lost substantial performance during the poisoned phase and recovered slowly (mean recovery delay about 119 tasks under the defined threshold). The change-aware variant was not an improvement overall; its result is retained as a useful negative experiment.

The rolling-window and decayed-confidence gates were too conservative, with only about 11% memory use and roughly 66% false quarantine during the clean pre-phase. This exposes a real design tension: strict confidence bounds can protect against poisoned memory while suppressing useful memory and starving the system of the evidence needed to recover.

The benchmark uses a deliberately simple Bernoulli task environment with known phase boundaries for the oracle only. It does not establish real-world causal effects. The p-values and confidence intervals describe this synthetic paired-seed experiment only. See `iteration17_results.json` for the complete output and verification digest.

## Hugging Face research targets

- [Hy-Memory-30B-A3B](https://huggingface.co/tencent/Hy-Memory-30B-A3B) — candidate memory-writing specialist; Apache-2.0 metadata. Not run here.
- [NeoHorse-1-4B](https://huggingface.co/TokenRhythm/NeoHorse-1-4B) — candidate routing/tool-use specialist; Apache-2.0 metadata. Not run here.
- [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) — candidate for long-context multimodal reasoning and agent orchestration; Apache-2.0, 35B total / 3B active per model card. HF metadata lists live inference providers, but this experiment did not invoke them.
- [Mistral 5 Nano / NemoChonk 95B Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) — 95.2B total / 6.7B active, long-context and agentic use. License is the Mistral 5 Ecosystem Open-Weight License, not plain MIT/Apache; review its MAAS and revenue clauses before deployment. Not run here.
- [Agent Memory Benchmarks](https://huggingface.co/datasets/clavia-labs/agent-memory-benchmarks) — MIT dataset card with official grades, cost/token logs, and trajectories. Dataset Viewer currently returned zero parsed rows and failed processing; archive artifacts require a separate extraction/analysis path.
- [Agent Memory Resilience & Poisoning Benchmark](https://huggingface.co/datasets/sumitaidev/agent-memory-resilience-benchmark) — Apache-2.0; 1,200 telemetry traces and 100 memory-bank records. Previously inspected in the project; recorded results are not independently reproduced by this script.

No model inference, fine-tuning, paid GPU job, or Hugging Face Space write occurred in this iteration. The current public Space remains a static SDK. Space-write authorization was not approved in the previous attempt, so no attempt is made to bypass or repeat it.
