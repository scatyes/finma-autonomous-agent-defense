import json
from pathlib import Path
import tempfile
import time
import tkinter as tk
from tkinter import ttk
import unittest
from kaan_havset_bridge import HavsetRcsInput
from kaan_kizilelma_tab import KizilelmaWingmanTab
from kaan_kizilelma_wingman import KizilelmaCoordinator
import kaan_suite_launcher as launcher
from kaan_swarm_failover_bridge import SwarmNodeState


class TestKizilelmaWingmanTab(unittest.TestCase):
    def test_tab_attached_and_exports_json(self):
        root = tk.Tk()
        root.withdraw()
        try:
            nb = ttk.Notebook(root)
            loaded = launcher.attach_tabs(nb)
            tab = KizilelmaWingmanTab(nb)
            with tempfile.TemporaryDirectory() as tmp:
                out = tab.export_json(Path(tmp) / "series_38_report.json")
                rep = json.loads(out.read_text(encoding="utf-8"))
        finally:
            root.destroy()
        self.assertIn("KIZILELMA Kol", loaded)
        self.assertEqual(rep["count"], 38)
        self.assertEqual(rep["approved"], 37)
        self.assertEqual(rep["rejected"], 1)
        self.assertEqual(rep["primary"], 1)
        self.assertEqual(rep["failover"], 37)
        self.assertTrue(rep["chain_valid"])
        self.assertEqual(len(rep["final_seal"]), 8)

    def test_stress_10k_native_loop(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(1200, 1000, 144, 0, 12, 990, 0)
        kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 720, 65)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        t0 = time.perf_counter()
        for _ in range(10000):
            step = coord.step(rcs_in, kizilelma, anka)
        elapsed = time.perf_counter() - t0
        self.assertTrue(step.mission_approved)
        self.assertEqual(step.fdr_seq, 10000)
        self.assertEqual(coord.ring.count, 64)
        self.assertLess(elapsed, 5.0)


if __name__ == "__main__":
    unittest.main()
