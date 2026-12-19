# GENESISMIND OMEGA — Iteration 17

## Memory trust, poisoning resistance, and recovery

This iteration turns prior memory-resilience research into a reproducible synthetic experiment. It compares eight policies over a controlled three-phase environment: clean memory, poisoned memory, and clean-memory recovery.

Policies include baseline-only, naive memory, an oracle upper bound, rolling-window and decayed-confidence gates, discounted Thompson sampling, change-aware Thompson sampling, and a shadow-evaluated Thompson policy.

The benchmark uses 100 paired seeds × 600 tasks per seed. It reports phase-specific success, memory-use rate, clean-phase baseline fallback, recovery delay, paired bootstrap confidence intervals, Monte Carlo paired sign-flip randomization p-values, Holm correction, and a SHA-256 result digest.

## Run

```bash
python -m unittest -v
python omega_memory_rsi.py > iteration17_results.json
```

Python standard library only.

## Results

| Policy | Overall | Clean pre | Poisoned | Recovery | Memory use |
|---|---:|---:|---:|---:|---:|
| Baseline only | 0.6239 | 0.6258 | 0.6190 | 0.6269 | 0.0000 |
| Naive memory | 0.6069 | 0.8193 | 0.1826 | 0.8188 | 1.0000 |
| Rolling-window gate | 0.6445 | 0.6895 | 0.6171 | 0.6269 | 0.1149 |
| Decayed-confidence gate | 0.6440 | 0.6909 | 0.6141 | 0.6269 | 0.1174 |
| Discounted Thompson | 0.6744 | 0.8070 | 0.5589 | 0.6572 | 0.4108 |
| Change-aware Thompson | 0.6609 | 0.8123 | 0.5413 | 0.6292 | 0.3873 |
| Shadow-evaluated Thompson | **0.7250** | 0.8096 | 0.5910 | 0.7743 | 0.5976 |
| Oracle context (upper bound) | 0.7524 | 0.8193 | 0.6190 | 0.8188 | 0.6667 |

Discounted Thompson was best among policies using only selected-action feedback (0.6744 overall; paired gain +0.0505 vs baseline; bootstrap 95% CI [0.04627, 0.05475]; Holm-adjusted p=0.0007). The shadow-evaluated variant reached 0.7250, but receives privileged counterfactual quality feedback on every task from an isolated evaluator, even when memory was not selected. This is an offline evaluation upper bound, not generally deployable online.

Always-use-memory collapsed under poisoning. The rolling-window and decayed-confidence policies were too conservative: only about 11% memory use, with about 66% clean-phase baseline fallback. That fallback metric is not a verified false-quarantine label. Thompson sampling had slower recovery (mean delay ~119 tasks); shadow evaluation recovered faster (~29 tasks) due to its privileged feedback.

## Interpretation and limits

- The environment is a simple synthetic Bernoulli task family, not a real model or agent.
- Oracle context knows hidden phase boundaries. Shadow Thompson receives counterfactual memory quality from an isolated evaluator on every task.
- No generated code is executed. Policies only select between a simulated memory suggestion and a simulated baseline.
- Bootstrap intervals and Monte Carlo paired sign-flip tests describe this synthetic experiment only; they are not evidence of real-world causal effects, AGI, or consciousness.
- The six automated tests pass locally.

## Hugging Face research targets

- [Hy-Memory-30B-A3B](https://huggingface.co/tencent/Hy-Memory-30B-A3B) — memory-writing candidate; Apache-2.0 metadata; not run here.
- [NeoHorse-1-4B](https://huggingface.co/TokenRhythm/NeoHorse-1-4B) — routing/tool-use candidate; Apache-2.0 metadata; not run here.
- [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) — long-context multimodal reasoning candidate; Apache-2.0, 35B total / 3B active per model card; live inference providers listed, not invoked.
- [Mistral 5 Nano / NemoChonk 95B Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) — 95.2B total / 6.7B active; custom Mistral 5 Ecosystem Open-Weight License with MAAS/revenue clauses; not run here.
- [Agent Memory Benchmarks](https://huggingface.co/datasets/clavia-labs/agent-memory-benchmarks) — MIT; official grades, usage logs, and trajectories. Dataset Viewer returned zero parsed rows and failed processing, so archive extraction is still required.
- [Agent Memory Resilience Benchmark](https://huggingface.co/datasets/sumitaidev/agent-memory-resilience-benchmark) — Apache-2.0; 1,200 telemetry traces and 100 memory-bank records.

No model inference, fine-tuning, paid GPU run, or Hugging Face Space write occurred. The existing OMEGA Space remains static; its previous write authorization was not approved and is not bypassed.

Created by Douglas Shane Davis; research architecture collaboration with ChatGPT. Iteration 17, 2026-12-19.
