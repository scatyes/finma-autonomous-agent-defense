import unittest
from kaan_fuel_reserve_bridge import eval_fuel_reserve

class TestKaanFuelReserve(unittest.TestCase):
    def test_fuel_thresholds(self):
        critical = eval_fuel_reserve(14)
        self.assertFalse(critical.mission_ok)
        self.assertTrue(critical.rtb_advisory)
        self.assertEqual(critical.reserve_margin_pct, 0)
        rtb = eval_fuel_reserve(15)
        self.assertTrue(rtb.mission_ok)
        self.assertTrue(rtb.rtb_advisory)
        self.assertEqual(rtb.reserve_margin_pct, 0)
        cruise = eval_fuel_reserve(55)
        self.assertTrue(cruise.mission_ok)
        self.assertFalse(cruise.rtb_advisory)
        self.assertEqual(cruise.reserve_margin_pct, 40)

if __name__ == "__main__":
    unittest.main()
