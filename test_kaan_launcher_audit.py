import json, subprocess, sys, unittest


class TestKaanLauncherAudit(unittest.TestCase):
    def test_headless_audit_cli_returns_valid_39_report(self):
        proc = subprocess.run(
            [sys.executable, "kaan_suite_launcher.py", "--audit"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        data = json.loads(proc.stdout)
        self.assertTrue(data["native_dll"])
        self.assertEqual(data["series_count"], 39)
        self.assertIn("KIZILELMA Kol", data["loaded_tabs"])
        audit = data["log_audit"]
        self.assertTrue(audit["valid"])
        self.assertEqual(audit["records"], 39)
        self.assertEqual(len(audit["final_seal"]), 8)


if __name__ == "__main__":
    unittest.main()
