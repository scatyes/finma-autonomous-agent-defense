import json, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
import kaan_v5_app
from kaan_rtos_fdr_tab import RtosMissionFdrTab, verify_forensic_report_file

class FakeBridge:
    def __init__(self):
        self.tampered = False
    def execute_cycle(self, bus_words, core_input, required_role, fleet, arinc429_word=None):
        risk = core_input.core_frame.risk_milli
        conf = core_input.core_frame.confidence_milli
        approved = (risk <= 19) and (conf >= 985)
        return SimpleNamespace(status=0 if approved else 3, approved=approved, bus_rc=0, arinc429_rc=0, stage_mask=0x1F if approved else 0x01, core_status=0 if approved else 2, routed_partition=2, action_code=0x0101 if approved else 0x0000, assigned_unit_id=1 if approved else 0, swarm_risk_milli=risk, swarm_utility_score=950 if approved else 0, swarm_approved=approved, fdr_record_rc=0, fdr_verify_rc=-1 if self.tampered else 0)
    def verify_fdr_seal(self):
        return -1 if self.tampered else 0
    def inject_fdr_tamper(self, byte_offset=8):
        self.tampered = True

class TestRtosFdrTab(unittest.TestCase):
    def _make_headless_tab(self):
        tab = RtosMissionFdrTab.__new__(RtosMissionFdrTab)
        tab.bridge = FakeBridge()
        tab.last_verdict = None
        tab.cycle_history = []
        tab.tamper_events = []
        tab.status_var = SimpleNamespace(set=lambda v: None)
        tab.seal_var = SimpleNamespace(set=lambda v: None)
        tab._log = lambda m: None
        return tab

    def test_header_status_and_tab_logic(self):
        self.assertIn("RTOS+FDR=AKTIF", kaan_v5_app.build_header_status())
        tab = self._make_headless_tab()
        v_ok = tab.run_nominal_cycle()
        self.assertTrue(v_ok.approved)
        self.assertEqual(v_ok.stage_mask, 0x1F)
        self.assertFalse(tab.run_scenario(risk_milli=113).approved)
        self.assertFalse(tab.run_scenario(confidence_milli=860).approved)
        self.assertNotEqual(tab.inject_tamper_and_check(8), 0)

    def test_post_flight_forensic_export_json_and_sha256(self):
        tab = self._make_headless_tab()
        tab.run_nominal_cycle()
        tab.run_scenario(risk_milli=113)
        with tempfile.TemporaryDirectory() as tmpdir:
            report_path = Path(tmpdir) / "post_flight_fdr.json"
            payload = tab.export_forensic_report(report_path, exported_at_utc="2026-12-19T05:30:00Z")
            self.assertEqual(payload["schema"], "KAAN_FINMA_FDR_FORENSIC_V1")
            self.assertEqual(payload["summary"]["total_cycles"], 2)
            self.assertEqual(payload["summary"]["approved_cycles"], 1)
            self.assertEqual(payload["summary"]["rejected_cycles"], 1)
            self.assertTrue(payload["fdr_seal_status"]["integrity_valid"])
            self.assertEqual(len(payload["sha256"]), 64)
            self.assertTrue(verify_forensic_report_file(report_path))
            raw = json.loads(report_path.read_text(encoding="utf-8"))
            raw["cycles"][1]["approved"] = True
            report_path.write_text(json.dumps(raw, indent=2), encoding="utf-8")
            self.assertFalse(verify_forensic_report_file(report_path))

    def test_forensic_export_captures_tamper_alert_state(self):
        tab = self._make_headless_tab()
        tab.run_nominal_cycle()
        tab.inject_tamper_and_check(8)
        with tempfile.TemporaryDirectory() as tmpdir:
            report_path = Path(tmpdir) / "tampered_fdr.json"
            payload = tab.export_forensic_report(report_path, exported_at_utc="2026-12-19T05:31:00Z")
            self.assertFalse(payload["fdr_seal_status"]["integrity_valid"])
            self.assertEqual(payload["fdr_seal_status"]["verdict"], "FDR_TAMPER_ALERT")
            self.assertEqual(payload["summary"]["tamper_injections"], 1)
            self.assertTrue(verify_forensic_report_file(report_path))

if __name__ == "__main__":
    unittest.main()