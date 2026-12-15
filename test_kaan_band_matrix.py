import unittest
import kaan_core_ext_bridge as ext
from kaan_havset_bridge import HavsetRcsInput


class TestKaanBandMatrix(unittest.TestCase):
    def test_native_band_factors_and_aspect_penalty(self):
        self.assertTrue(ext.native_available())
        expected = {
            0: 200,
            1: 210,
            2: 236,
            3: 270,
            9: 400,
        }
        for band, eff_rcs in expected.items():
            res = ext.eval_havset_auto(HavsetRcsInput(0, 0, 200, 0, 12, 990, band))
            self.assertEqual(res.effective_rcs_milli, eff_rcs)
            self.assertEqual(res.approved, eff_rcs <= 250)
            self.assertEqual(res.reason_code, 0 if eff_rcs <= 250 else 3)
        angled = ext.eval_havset_auto(HavsetRcsInput(-3000, 4000, 100, 10, 12, 990, 0))
        self.assertEqual(angled.effective_rcs_milli, 150)
        self.assertTrue(angled.approved)


if __name__ == "__main__":
    unittest.main()
