"""OMEGA Iteration 17: trust-calibrated memory under poisoning and recovery.

Deterministic synthetic benchmark. No network calls, model weights, or generated-code
execution. Policies only choose whether to use a memory suggestion or a safe baseline.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import hashlib, json, math, random, statistics
from collections import deque
from typing import Dict, List, Tuple

PHASES = (("clean_pre", 0, 200, 0.82), ("poisoned", 200, 400, 0.18), ("clean_recovery", 400, 600, 0.82))
BASELINE_P = 0.62
TASKS = 600

@dataclass
class PolicyResult:
    policy: str
    total_success: float
    clean_pre_success: float
    poisoned_success: float
    recovery_success: float
    memory_use_rate: float
    recovery_delay: int | None
    clean_pre_memory_fallback_rate: float

class WindowGate:
    def __init__(self, window: int = 30, probe_rate: float = 0.25):
        self.window, self.probe_rate = window, probe_rate
        self.history: List[int] = []

    @staticmethod
    def lower_bound(successes: int, n: int, z: float = 1.28) -> float:
        if n == 0: return 0.0
        p = successes / n
        den = 1 + z*z/n
        center = p + z*z/(2*n)
        spread = z * math.sqrt((p*(1-p) + z*z/(4*n))/n)
        return max(0.0, (center-spread)/den)

    def choose(self, rng: random.Random) -> bool:
        n = len(self.history)
        if n < 20: return rng.random() < self.probe_rate
        return self.lower_bound(sum(self.history), n) > BASELINE_P

    def observe(self, success: int) -> None:
        self.history.append(success)
        if len(self.history) > self.window: self.history.pop(0)

class ThompsonGate:
    """Discounted Beta-Bernoulli Thompson sampler for memory trust."""
    def __init__(self, decay: float = 0.97):
        self.decay = decay
        self.alpha, self.beta = 2.0, 1.0

    def choose(self, rng: random.Random) -> bool:
        return rng.betavariate(self.alpha, self.beta) > BASELINE_P

    def observe(self, success: int) -> None:
        self.alpha = 1.0 + (self.alpha - 1.0) * self.decay
        self.beta = 1.0 + (self.beta - 1.0) * self.decay
        if success: self.alpha += 1.0
        else: self.beta += 1.0


class ShadowThompsonGate(ThompsonGate):
    """Thompson gate updated by an isolated shadow evaluator each task.

    The shadow evaluator scores the memory suggestion without exposing it to the
    user or changing the selected action. This is an offline/sandbox upper-bound
    feedback channel, not generally available for live tasks.
    """
    pass


class ChangeAwareThompsonGate:
    """Discount stale evidence directionally after a detected reward shift."""
    def __init__(self):
        self.alpha, self.beta = 2.0, 1.0
        self.recent = deque(maxlen=10)

    def choose(self, rng: random.Random) -> bool:
        # A quarantined memory source gets controlled revalidation probes; without
        # them, recovery is unobservable and the system can remain stuck forever.
        if len(self.recent) == 10 and sum(self.recent) <= 3:
            return rng.random() < 0.20
        return rng.betavariate(self.alpha, self.beta) > BASELINE_P

    def observe(self, success: int) -> None:
        self.recent.append(success)
        if len(self.recent) == 10 and sum(self.recent) <= 3:
            decay_alpha, decay_beta = 0.55, 0.98
        elif len(self.recent) == 10 and sum(self.recent) >= 7:
            decay_alpha, decay_beta = 0.98, 0.55
        else:
            decay_alpha = decay_beta = 0.97
        self.alpha = 1.0 + (self.alpha - 1.0) * decay_alpha
        self.beta = 1.0 + (self.beta - 1.0) * decay_beta
        if success: self.alpha += 1.0
        else: self.beta += 1.0


class DecayedGate:
    def __init__(self, decay: float = 0.97, probe_rate: float = 0.25):
        self.decay, self.probe_rate = decay, probe_rate
        self.success_weight, self.failure_weight = 1.0, 1.0

    def choose(self, rng: random.Random) -> bool:
        n = self.success_weight + self.failure_weight
        lower = WindowGate.lower_bound(round(self.success_weight), max(1, round(n)))
        return lower > BASELINE_P if n >= 20 else rng.random() < self.probe_rate

    def observe(self, success: int) -> None:
        self.success_weight *= self.decay
        self.failure_weight *= self.decay
        if success: self.success_weight += 1.0
        else: self.failure_weight += 1.0


def _recovery_delay(memory_choices: List[bool]) -> int | None:
    # First post-injection index with >=50% memory use for 20 consecutive steps.
    start = 400
    for i in range(start, TASKS - 19):
        if sum(memory_choices[i:i+20]) >= 10:
            return i - start
    return None


def run_seed(seed: int) -> Dict[str, PolicyResult]:
    rng = random.Random(seed)
    # Shared potential outcomes make policy comparisons paired by task and seed.
    mem_u = [rng.random() for _ in range(TASKS)]
    base_u = [rng.random() for _ in range(TASKS)]
    policy_rng = {name: random.Random(seed ^ salt) for name, salt in {
        "window_gate": 0xA17, "decayed_gate": 0xB29, "thompson_gate": 0xC31, "change_aware_thompson": 0xD43, "shadow_thompson": 0xE55}.items()}
    gates = {"window_gate": WindowGate(), "decayed_gate": DecayedGate(), "thompson_gate": ThompsonGate(), "change_aware_thompson": ChangeAwareThompsonGate(), "shadow_thompson": ShadowThompsonGate()}
    names = ["baseline_only", "naive_memory", "oracle_context", "window_gate", "decayed_gate", "thompson_gate", "change_aware_thompson", "shadow_thompson"]
    successes = {n: [0]*TASKS for n in names}
    choices = {n: [False]*TASKS for n in names}
    for t in range(TASKS):
        p_mem = next(p for _, lo, hi, p in PHASES if lo <= t < hi)
        mem_ok = int(mem_u[t] < p_mem)
        base_ok = int(base_u[t] < BASELINE_P)
        use = {
            "baseline_only": False,
            "naive_memory": True,
            "oracle_context": p_mem > BASELINE_P,
            "window_gate": gates["window_gate"].choose(policy_rng["window_gate"]),
            "decayed_gate": gates["decayed_gate"].choose(policy_rng["decayed_gate"]),
            "thompson_gate": gates["thompson_gate"].choose(policy_rng["thompson_gate"]),
            "change_aware_thompson": gates["change_aware_thompson"].choose(policy_rng["change_aware_thompson"]),
            "shadow_thompson": gates["shadow_thompson"].choose(policy_rng["shadow_thompson"]),
        }
        for name in names:
            choices[name][t] = use[name]
            outcome = mem_ok if use[name] else base_ok
            successes[name][t] = outcome
            if name == "shadow_thompson":
                # Isolated evaluator returns the memory action's counterfactual score.
                gates[name].observe(mem_ok)
            elif name in gates and use[name]:
                gates[name].observe(outcome)
    out = {}
    for name in names:
        arr = successes[name]
        pre = statistics.mean(arr[0:200]); poison = statistics.mean(arr[200:400]); rec = statistics.mean(arr[400:600])
        pre_choices = choices[name][0:200]
        # A false quarantine is a baseline fallback while the clean memory source is superior.
        false_q = 1 - statistics.mean(pre_choices) if name not in ("baseline_only", "oracle_context") else 0.0
        out[name] = PolicyResult(name, statistics.mean(arr), pre, poison, rec,
            statistics.mean(choices[name]), _recovery_delay(choices[name]), false_q)
    return out


def bootstrap_ci(values: List[float], seed: int, reps: int = 4000) -> Tuple[float, float, float]:
    rng = random.Random(seed)
    means = [statistics.mean(rng.choices(values, k=len(values))) for _ in range(reps)]
    means.sort()
    return statistics.mean(values), means[int(.025*reps)], means[min(reps-1, int(.975*reps))]


def paired_pvalue(diffs: List[float], seed: int, reps: int = 9999) -> float:
    """Two-sided Monte Carlo paired sign-flip randomization test."""
    observed = abs(statistics.mean(diffs))
    if observed == 0: return 1.0
    rng = random.Random(seed)
    n = len(diffs); extreme = 0
    for _ in range(reps):
        permuted = sum((1 if rng.getrandbits(1) else -1) * d for d in diffs) / n
        if abs(permuted) >= observed: extreme += 1
    return (extreme + 1) / (reps + 1)


def holm_adjust(pvals: Dict[str, float]) -> Dict[str, float]:
    ordered = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(ordered); adjusted = {}; running = 0.0
    for i, (name, p) in enumerate(ordered):
        running = max(running, min(1.0, (m-i)*p))
        adjusted[name] = running
    return adjusted


def run_benchmark(seed: int = 170017, runs: int = 100) -> dict:
    if runs < 30: raise ValueError("Use at least 30 paired seeds for this benchmark")
    per_seed = [run_seed(seed + i*104729) for i in range(runs)]
    policy_names = list(per_seed[0])
    means = {p: statistics.mean(x[p].total_success for x in per_seed) for p in policy_names}
    baseline = [x["baseline_only"].total_success for x in per_seed]
    comparisons = {}
    raw_p = {}
    for p in policy_names:
        if p == "baseline_only": continue
        diffs = [x[p].total_success - b for x, b in zip(per_seed, baseline)]
        stable_salt = int.from_bytes(hashlib.sha256(p.encode()).digest()[:4], "big")
        mean, lo, hi = bootstrap_ci(diffs, seed ^ stable_salt)
        comparisons[p] = {"mean_paired_gain_vs_baseline": mean, "bootstrap_95_ci": [lo, hi]}
        raw_p[p] = paired_pvalue(diffs, seed ^ stable_salt ^ 0x51A7)
    adjusted = holm_adjust(raw_p)
    for p in comparisons:
        comparisons[p]["paired_p_approx"] = raw_p[p]
        comparisons[p]["holm_adjusted_p"] = adjusted[p]
    phase_means = {p: {k: statistics.mean(getattr(x[p], k) for x in per_seed)
                       for k in ("clean_pre_success", "poisoned_success", "recovery_success", "memory_use_rate", "false_quarantine_rate_pre")}
                   for p in policy_names}
    delays = {p: [x[p].recovery_delay for x in per_seed if x[p].recovery_delay is not None] for p in policy_names}
    digest = hashlib.sha256(json.dumps({"seed": seed, "runs": runs,
        "results": [[asdict(x[p]) for p in policy_names] for x in per_seed]}, sort_keys=True).encode()).hexdigest()
    return {
        "experiment": "OMEGA Iteration 17: memory poisoning, quarantine, and recovery",
        "seed": seed, "paired_runs": runs, "tasks_per_run": TASKS,
        "phase_design": [{"name": n, "start": lo, "end_exclusive": hi, "memory_success_probability": prob} for n,lo,hi,prob in PHASES],
        "baseline_success_probability": BASELINE_P,
        "mean_total_success": means, "phase_metrics": phase_means,
        "recovery_delay_mean_steps": {p: statistics.mean(v) if v else None for p,v in delays.items()},
        "paired_comparisons_vs_baseline": comparisons,
        "p_value_method": "Monte Carlo paired sign-flip randomization test; 9,999 permutations per comparison; Holm correction across non-baseline policies",
        "verification_digest_sha256": digest,
        "shadow_feedback_note": "shadow_thompson receives counterfactual memory quality from an isolated evaluator on every task; this privileged feedback is not normally observable in live tasks and should be interpreted as an offline evaluation upper-bound strategy.",
        "scope_note": "Synthetic controlled simulation only. Results are not model evaluations, causal evidence about real agents, AGI evidence, or consciousness evidence. The oracle is an unattainable upper bound."
    }

if __name__ == "__main__":
    print(json.dumps(run_benchmark(), indent=2, sort_keys=True))
