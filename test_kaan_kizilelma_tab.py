import json, tkinter as tk
from tkinter import ttk
import unittest
from kaan_kizilelma_tab import KizilelmaWingmanTab
import kaan_suite_launcher as launcher


class TestKizilelmaWingmanTab(unittest.TestCase):
    def test_tab_attached_and_runs_series_38(self):
        root = tk.Tk()
        root.withdraw()
        try:
            nb = ttk.Notebook(root)
            loaded = launcher.attach_tabs(nb)
            tab = KizilelmaWingmanTab(nb)
            rep = tab.run_series()
        finally:
            root.destroy()
        self.assertIn("KIZILELMA Kol", loaded)
        self.assertEqual(rep["count"], 38)
        self.assertEqual(rep["approved"], 37)
        self.assertEqual(rep["rejected"], 1)
        self.assertEqual(rep["primary"], 1)
        self.assertEqual(rep["failover"], 37)


if __name__ == "__main__":
    unittest.main()
