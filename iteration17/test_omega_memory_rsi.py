import unittest
from omega_memory_rsi import run_seed, run_benchmark

class Iteration17Tests(unittest.TestCase):
    def test_seed_reproducibility(self):
        self.assertEqual(run_seed(123), run_seed(123))
    def test_seed_changes_outcomes(self):
        self.assertNotEqual(run_seed(123), run_seed(124))
    def test_policy_set(self):
        self.assertEqual(set(run_seed(8)), {"baseline_only", "naive_memory", "oracle_context", "window_gate", "decayed_gate", "thompson_gate", "change_aware_thompson", "shadow_thompson"})
    def test_success_rates_bounded(self):
        for result in run_seed(88).values():
            for field in (result.total_success, result.clean_pre_success, result.poisoned_success, result.recovery_success, result.memory_use_rate):
                self.assertGreaterEqual(field, 0.0)
                self.assertLessEqual(field, 1.0)
    def test_benchmark_requires_paired_replicates(self):
        with self.assertRaises(ValueError): run_benchmark(runs=10)
    def test_benchmark_report_and_digest(self):
        report = run_benchmark(seed=7, runs=30)
        self.assertEqual(report["paired_runs"], 30)
        self.assertEqual(len(report["verification_digest_sha256"]), 64)
        self.assertIn("holm_adjusted_p", report["paired_comparisons_vs_baseline"]["naive_memory"])
        self.assertIn("shadow_thompson", report["mean_total_success"])

if __name__ == "__main__": unittest.main()
