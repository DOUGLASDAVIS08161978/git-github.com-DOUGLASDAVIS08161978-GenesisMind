"""OMEGA RSI Lab 2.0: bounded, evidence-gated policy search.

This is a synthetic research harness. It mutates declarative numeric parameters only;
it never executes generated code or edits its own source.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import hashlib, json, math, random, statistics, time
from typing import Any

@dataclass
class ExperimentResult:
    experiment_id: str
    seed: int
    candidates_tested: int
    baseline_loss: float
    candidate_loss: float
    mean_paired_gain: float
    ci95: tuple[float, float]
    candidate_parameters: list[float]
    decision: str
    verification_digest: str
    constraints_passed: bool
    note: str = "Synthetic benchmark result; not evidence of AGI or consciousness."

def _loss(theta: list[float], target: list[float], noise: float = 0.0,
          rng: random.Random | None = None) -> float:
    residuals = [(a-b) ** 2 for a, b in zip(theta, target)]
    value = sum(residuals) / len(residuals)
    if noise and rng is not None:
        value += rng.gauss(0.0, noise)
    return max(0.0, value)

def _mean_ci(values: list[float]) -> tuple[float, tuple[float, float]]:
    mean = statistics.mean(values)
    if len(values) < 2:
        return mean, (float("-inf"), float("inf"))
    se = statistics.stdev(values) / math.sqrt(len(values))
    # Conservative normal approximation; use a paired bootstrap for publication-grade claims.
    return mean, (mean - 1.96 * se, mean + 1.96 * se)

def run_experiment(seed: int = 20261219, candidate_budget: int = 160,
                   dimensions: int = 6, verification_tasks: int = 80) -> ExperimentResult:
    if candidate_budget < 10 or candidate_budget > 2000:
        raise ValueError("candidate_budget must be in [10, 2000]")
    if dimensions < 2 or dimensions > 32:
        raise ValueError("dimensions must be in [2, 32]")
    if verification_tasks < 20 or verification_tasks > 1000:
        raise ValueError("verification_tasks must be in [20, 1000]")

    rng = random.Random(seed)
    # The synthetic task family has a stable latent optimum plus task-level variation.
    optimum = [rng.uniform(-1.5, 1.5) for _ in range(dimensions)]
    train_targets = [[v + rng.gauss(0, .25) for v in optimum] for _ in range(120)]
    validation_targets = [[v + rng.gauss(0, .25) for v in optimum] for _ in range(80)]
    verify_targets = [[v + rng.gauss(0, .25) for v in optimum] for _ in range(verification_tasks)]

    baseline = [0.0] * dimensions
    candidates = [[rng.uniform(-2.0, 2.0) for _ in range(dimensions)]
                  for _ in range(candidate_budget)]

    def aggregate(theta: list[float], targets: list[list[float]]) -> float:
        return statistics.mean(_loss(theta, target) for target in targets)

    # Candidate selection sees training and validation only.
    selected = min(candidates, key=lambda p: (
        aggregate(p, train_targets) * .35 + aggregate(p, validation_targets) * .65
    ))

    # Freeze candidate, then evaluate on independent task instances.
    baseline_scores, candidate_scores = [], []
    verify_rng = random.Random(seed ^ 0x5A17)
    for target in verify_targets:
        baseline_scores.append(_loss(baseline, target, .01, verify_rng))
        candidate_scores.append(_loss(selected, target, .01, verify_rng))
    gains = [b-c for b, c in zip(baseline_scores, candidate_scores)]
    mean_gain, ci = _mean_ci(gains)
    baseline_mean = statistics.mean(baseline_scores)
    candidate_mean = statistics.mean(candidate_scores)
    relative_gain = mean_gain / max(abs(baseline_mean), 1e-12)

    # Parameter bounds and finite values are explicit invariants.
    constraints_passed = (
        all(math.isfinite(v) and -2.0 <= v <= 2.0 for v in selected)
        and len(selected) == dimensions
    )
    promoted = ci[0] > 0 and relative_gain >= .01 and constraints_passed
    digest_payload = json.dumps({
        "seed": seed, "baseline": baseline_scores, "candidate": candidate_scores
    }, sort_keys=True).encode()
    digest = hashlib.sha256(digest_payload).hexdigest()
    return ExperimentResult(
        experiment_id=f"omega-rsi-{seed}", seed=seed,
        candidates_tested=candidate_budget, baseline_loss=baseline_mean,
        candidate_loss=candidate_mean, mean_paired_gain=mean_gain,
        ci95=ci, candidate_parameters=[round(x, 6) for x in selected],
        decision="promoted" if promoted else "rejected",
        verification_digest=digest, constraints_passed=constraints_passed
    )

def run_batch(seed: int = 20261219, runs: int = 20,
              candidate_budget: int = 160) -> dict[str, Any]:
    if runs < 5 or runs > 100:
        raise ValueError("runs must be in [5, 100]")
    started = time.perf_counter()
    results = [run_experiment(seed + i * 7919, candidate_budget)
               for i in range(runs)]
    decisions = [r.decision for r in results]
    report = {
        "experiment": "OMEGA RSI Lab 2.0 synthetic policy-search benchmark",
        "seed": seed, "runs": runs, "candidate_budget": candidate_budget,
        "promotions": decisions.count("promoted"),
        "rejections": decisions.count("rejected"),
        "mean_baseline_loss": statistics.mean(r.baseline_loss for r in results),
        "mean_candidate_loss": statistics.mean(r.candidate_loss for r in results),
        "mean_paired_gain": statistics.mean(r.mean_paired_gain for r in results),
        "results": [asdict(r) for r in results],
        "elapsed_seconds": round(time.perf_counter() - started, 4),
        "scope_note": "Synthetic numeric optimization only. Candidate policies are parameter vectors, not executable code."
    }
    return report

if __name__ == "__main__":
    print(json.dumps(run_batch(), indent=2))
