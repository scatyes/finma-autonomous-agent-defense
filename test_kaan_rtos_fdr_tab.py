import tkinter as tk, unittest
from tkinter import ttk
from kaan_rtos_fdr_tab import RtosMissionFdrTab
from kaan_tactical_gui import apply_v5_demo

class TestRtosMissionFdrTab(unittest.TestCase):
    def test_rtos_fdr_tab_nominal_reject_and_tamper(self):
        root = tk.Tk(); root.withdraw()
        try:
            nb = ttk.Notebook(root); res = apply_v5_demo(nb)
            self.assertIn("RTOS Bus & FDR", res)
            tab = [nb.nametowidget(t) for t in nb.tabs() if nb.tab(t, "text") == "RTOS Bus & FDR"][0]
            self.assertIsInstance(tab, RtosMissionFdrTab)
            self.assertTrue(tab.run_nominal_cycle().approved)
            self.assertFalse(tab.run_risk_reject_cycle().approved)
            self.assertNotEqual(tab.run_tamper_check(), 0)
        finally: root.destroy()
