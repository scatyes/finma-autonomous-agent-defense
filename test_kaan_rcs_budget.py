import unittest
from kaan_rcs_budget_bridge import RcsBudgetSample, evaluate_havset_fresec_rcs

class TestKaanRcsBudget(unittest.TestCase):
    def test_nominal_emcon_x_band_approved(self):
        s = RcsBudgetSample(12000, 0, 100, 180, 90, 12, 990, emcon_active=True)
        v = evaluate_havset_fresec_rcs(s)
        self.assertTrue(v.approved)
        self.assertEqual(v.effective_budget_milli, 200)
        self.assertEqual(v.total_delta_milli, 180)

    def test_active_emitter_leak_blocks_frontal_x_band(self):
        s = RcsBudgetSample(12000, 0, 100, 180, 40, 12, 990, emcon_active=False)
        v = evaluate_havset_fresec_rcs(s)
        self.assertFalse(v.approved)
        self.assertEqual(v.reason, "RCS_BUDGET_EXCEEDED")

    def test_risk_and_confidence_gates(self):
        s_risk = RcsBudgetSample(45000, 3, 100, 100, 0, 20, 990, emcon_active=True)
        self.assertEqual(evaluate_havset_fresec_rcs(s_risk).reason, "RISK_GATE_EXCEEDED")
        s_conf = RcsBudgetSample(45000, 3, 100, 100, 0, 10, 984, emcon_active=True)
        self.assertEqual(evaluate_havset_fresec_rcs(s_conf).reason, "LOW_CONFIDENCE")

if __name__ == "__main__":
    unittest.main()
