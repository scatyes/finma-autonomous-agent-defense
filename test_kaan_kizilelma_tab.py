import json, tempfile, time, tkinter as tk, unittest
from pathlib import Path
from tkinter import ttk
from kaan_havset_bridge import HavsetRcsInput
from kaan_kizilelma_tab import KizilelmaWingmanTab, load_series_file
from kaan_kizilelma_wingman import KizilelmaCoordinator, verify_jsonl
import kaan_suite_launcher as launcher
from kaan_swarm_failover_bridge import SwarmNodeState
class TestKizilelmaWingmanTab(unittest.TestCase):
    def test_tab_attached_and_runtime_series_loader(self):
        root = tk.Tk()
        root.withdraw()
        try:
            nb = ttk.Notebook(root)
            loaded = launcher.attach_tabs(nb)
            tab = KizilelmaWingmanTab(nb)
            with tempfile.TemporaryDirectory() as tmp:
                out = tab.export_json(Path(tmp) / "series_39_report.json")
                rep = json.loads(out.read_text(encoding="utf-8"))
                log_p = tab.export_jsonl_log(Path(tmp) / "sortie_39.jsonl")
                self.assertTrue(verify_jsonl(log_p))
                self.assertEqual(len(log_p.read_text(encoding="utf-8").splitlines()), 39)
                custom = Path(tmp) / "custom.txt"
                custom.write_text("144\n413\n", encoding="utf-8")
                c_rep = tab.run_series(custom)
                self.assertEqual(c_rep["count"], 2)
                self.assertEqual(c_rep["approved"], 1)
                self.assertEqual(c_rep["primary"], 1)
                self.assertEqual(c_rep["failover"], 1)
                empty_f = Path(tmp) / "empty.txt"
                empty_f.write_text("", encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_series_file(empty_f)
        finally:
            root.destroy()
        self.assertIn("KIZILELMA Kol", loaded)
        self.assertEqual(rep["count"], 39)
        self.assertEqual(rep["approved"], 37)
        self.assertEqual(rep["rejected"], 2)
        self.assertEqual(rep["primary"], 1)
        self.assertEqual(rep["failover"], 38)
        self.assertTrue(rep["chain_valid"])
    def test_stress_10k_native_loop(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(1200, 1000, 144, 0, 12, 990, 0)
        kiz = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 720, 65)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        t0 = time.perf_counter()
        for _ in range(10000):
            step = coord.step(rcs_in, kiz, anka)
        self.assertTrue(step.mission_approved)
        self.assertEqual(step.fdr_seq, 10000)
        self.assertEqual(coord.ring.count, 64)
        self.assertLess(time.perf_counter() - t0, 5.0)
if __name__ == "__main__":
    unittest.main()
