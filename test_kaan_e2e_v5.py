import tkinter as tk
from tkinter import ttk
import unittest
from kaan_rcs_budget_bridge import RcsBudgetSample, evaluate_havset_fresec_rcs
import kaan_tactical_gui as gui

class TestKaanE2EV5(unittest.TestCase):
    def test_four_tabs_attached_idempotently(self):
        root = tk.Tk()
        root.withdraw()
        try:
            nb = ttk.Notebook(root)
            gui.attach_kaan_tabs(nb)
            gui.attach_kaan_tabs(nb)
            titles = [nb.tab(t, "text") for t in nb.tabs()]
            self.assertEqual(
                titles,
                ["Sensor Fuzyon", "IWB Kapisi", "TULGAR HMD", "HAVSET/FRESEC RCS", "RTOS Bus & FDR"],
            )
        finally:
            root.destroy()

    def test_rcs_gate_blocks_113_milli_risk_and_allows_nominal(self):
        nominal = RcsBudgetSample(12000, 0, 100, 180, 90, 19, 985, emcon_active=True)
        self.assertTrue(evaluate_havset_fresec_rcs(nominal).approved)
        blocked = RcsBudgetSample(12000, 0, 100, 180, 90, 113, 985, emcon_active=True)
        verdict = evaluate_havset_fresec_rcs(blocked)
        self.assertFalse(verdict.approved)
        self.assertEqual(verdict.reason, "RISK_GATE_EXCEEDED")

if __name__ == "__main__":
    unittest.main()
