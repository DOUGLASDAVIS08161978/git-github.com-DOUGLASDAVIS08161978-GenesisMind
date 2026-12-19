import unittest
from omega_rsi_lab import run_experiment, run_batch

class OmegaRSITests(unittest.TestCase):
    def test_reproducible_seed(self):
        a = run_experiment(seed=1234, candidate_budget=40)
        b = run_experiment(seed=1234, candidate_budget=40)
        self.assertEqual(a.verification_digest, b.verification_digest)
        self.assertEqual(a.candidate_parameters, b.candidate_parameters)

    def test_independent_verification_digest(self):
        a = run_experiment(seed=1234, candidate_budget=40)
        b = run_experiment(seed=1235, candidate_budget=40)
        self.assertNotEqual(a.verification_digest, b.verification_digest)

    def test_parameter_constraints(self):
        result = run_experiment(seed=77, candidate_budget=40)
        self.assertTrue(result.constraints_passed)
        self.assertTrue(all(-2 <= x <= 2 for x in result.candidate_parameters))

    def test_batch_shape(self):
        report = run_batch(seed=10, runs=5, candidate_budget=20)
        self.assertEqual(report["runs"], 5)
        self.assertEqual(report["promotions"] + report["rejections"], 5)

    def test_reject_invalid_budget(self):
        with self.assertRaises(ValueError):
            run_experiment(candidate_budget=2)

if __name__ == "__main__":
    unittest.main()
