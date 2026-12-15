import unittest
from kaan_sortie_budget_bridge import SortieBudgetInput, eval_sortie_budget

class TestKaanSortieBudget(unittest.TestCase):
    def test_nominal_ready_and_fail_masks(self):
        ok = eval_sortie_budget(SortieBudgetInput(141, 650, 55, 12, 992))
        self.assertTrue(ok.ready)
        self.assertEqual(ok.fail_mask, 0)
        bad_all = eval_sortie_budget(SortieBudgetInput(251, 399, 14, 20, 984))
        self.assertFalse(bad_all.ready)
        self.assertEqual(bad_all.fail_mask, 31)

if __name__ == "__main__":
    unittest.main()
