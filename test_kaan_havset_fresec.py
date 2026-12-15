import unittest
from kaan_havset_bridge import HavsetRcsInput, eval_havset_rcs

class TestHavsetFresec(unittest.TestCase):
    def test_nominal_x_band_approved(self):
        res = eval_havset_rcs(HavsetRcsInput(1200, 1000, 110, 80, 12, 992, 0))
        self.assertTrue(res.approved)
        self.assertEqual(res.reason_code, 0)
        self.assertLessEqual(res.effective_rcs_milli, 250)

    def test_vhf_band_exceeds_rcs_budget(self):
        res = eval_havset_rcs(HavsetRcsInput(6000, 2000, 130, 70, 10, 995, 3))
        self.assertFalse(res.approved)
        self.assertEqual(res.reason_code, 3)

    def test_gate_risk_and_conf_rejection(self):
        low_conf = eval_havset_rcs(HavsetRcsInput(0, 0, 100, 20, 10, 984, 0))
        high_risk = eval_havset_rcs(HavsetRcsInput(0, 0, 100, 20, 20, 990, 0))
        self.assertEqual(low_conf.reason_code, 1)
        self.assertEqual(high_risk.reason_code, 2)

if __name__ == "__main__":
    unittest.main()
