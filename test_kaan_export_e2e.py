import json, os, subprocess, sys, tempfile, tkinter as tk, unittest
from pathlib import Path
from tkinter import ttk
from kaan_kizilelma_tab import KizilelmaWingmanTab


class TestKaanExportE2E(unittest.TestCase):
    def test_default_export_names_and_strict_seq_cli(self):
        repo_root = Path.cwd()
        verifier = repo_root / "kaan_verify_log.py"
        series_file = repo_root / "series_milli.txt"
        root = tk.Tk()
        root.withdraw()
        try:
            nb = ttk.Notebook(root)
            tab = KizilelmaWingmanTab(nb)
            with tempfile.TemporaryDirectory() as tmp:
                old_cwd = Path.cwd()
                os.chdir(tmp)
                try:
                    rep_p = tab.export_json("series_39_report.json", series_path=series_file)
                    log_p = tab.export_jsonl_log("sortie_39.jsonl", series_path=series_file)
                    rep = json.loads(rep_p.read_text(encoding="utf-8"))
                    proc = subprocess.run(
                        [sys.executable, str(verifier), "--strict-seq", str(log_p)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                finally:
                    os.chdir(old_cwd)
                self.assertEqual(proc.returncode, 0)
                audit = json.loads(proc.stdout)
        finally:
            root.destroy()
        self.assertEqual(rep["count"], 39)
        self.assertEqual(rep["approved"], 37)
        self.assertEqual(rep["rejected"], 2)
        self.assertTrue(audit["valid"])
        self.assertEqual(audit["records"], 39)
        self.assertEqual(audit["final_seal"], rep["final_seal"])


if __name__ == "__main__":
    unittest.main()
