import unittest
import tkinter as tk
from tkinter import ttk
from kaan_live_scenario_tab import LiveScenarioTab, ScenarioBridgeAdapter

class TestKaanLiveScenarioTab(unittest.TestCase):
    def test_adapter_scenarios_and_step(self):
        adapter = ScenarioBridgeAdapter()
        names = adapter.get_scenario_names()
        self.assertTrue(len(names) >= 1)
        step0 = adapter.run_step(names[0], 0)
        for key in ("tick", "bus_status", "finma_gate", "trust_score", "kizilelma_01", "anka_3_02"):
            self.assertIn(key, step0)

    def test_gui_tab_widget_update(self):
        root = tk.Tk()
        root.withdraw()
        nb = ttk.Notebook(root)
        tab = LiveScenarioTab(nb)
        nb.add(tab, text="Test")
        sample = tab.runner.run_step("SCENARIO_3_0xDEAD_INJECTION_BLOCK", 3)
        tab._update_view(sample)
        self.assertIn("FINMA Gate:", tab.lbl_gate.cget("text"))
        self.assertTrue(len(tab.log_text.get("1.0", tk.END).strip()) > 0)
        root.destroy()

if __name__ == "__main__":
    unittest.main(verbosity=2)