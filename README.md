# GENESISMIND OMEGA — Recursive Improvement Laboratory

Research platform for auditable, bounded, evidence-gated experiments in cognitive architecture improvement.

## Iteration 16: RSI Lab 2.0

This repository starts the OMEGA research line separately from the existing `nexus_agi` Lumina application. It provides a safe experiment harness: candidate generation is restricted to declarative parameters, candidates are evaluated against baselines across paired seeds, and promotion is blocked unless independent verification and explicit invariants pass.

### Research principles
- No autonomous execution of generated source code.
- No writes to protected branches from the experiment loop.
- Validation and verification are distinct; use separate task families and seeds.
- Multiple-candidate search is recorded; use correction for repeated comparisons.
- Preserve prior policy snapshots and support explicit rollback.
- Persistent memory records are not evidence of consciousness or AGI.

See `omega_rsi_lab.py`, `test_omega_rsi_lab.py`, and `app.py`.

Created by Douglas Shane Davis; architecture research collaboration with ChatGPT.
