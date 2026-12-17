import unittest
from types import SimpleNamespace
import kaan_v5_app
from kaan_rtos_fdr_tab import RtosMissionFdrTab


class FakeBridge:
    def __init__(self):
        self.tampered = False

    def execute_cycle(self, bus_words, core_input, required_role, fleet, arinc429_word=None):
        risk = core_input.core_frame.risk_milli
        conf = core_input.core_frame.confidence_milli
        approved = (risk <= 19) and (conf >= 985)
        return SimpleNamespace(
            status=0 if approved else 3,
            approved=approved,
            bus_rc=0,
            arinc429_rc=0,
            stage_mask=0x1F if approved else 0x01,
            core_status=0 if approved else 2,
            routed_partition=2,
            action_code=0x0101 if approved else 0x0000,
            assigned_unit_id=1 if approved else 0,
            swarm_risk_milli=risk,
            swarm_utility_score=950 if approved else 0,
            swarm_approved=approved,
            fdr_record_rc=0,
            fdr_verify_rc=-1 if self.tampered else 0,
        )

    def verify_fdr_seal(self):
        return -1 if self.tampered else 0

    def inject_fdr_tamper(self, byte_offset=8):
        self.tampered = True


class TestRtosFdrTab(unittest.TestCase):
    def test_header_status_and_tab_logic(self):
        hdr = kaan_v5_app.build_header_status()
        self.assertIn("RTOS+FDR=AKTIF", hdr)
        tab = RtosMissionFdrTab.__new__(RtosMissionFdrTab)
        tab.bridge = FakeBridge()
        tab.last_verdict = None
        tab.status_var = SimpleNamespace(set=lambda v: None)
        tab.seal_var = SimpleNamespace(set=lambda v: None)
        tab._log = lambda m: None
        v_ok = tab.run_nominal_cycle()
        self.assertTrue(v_ok.approved)
        self.assertEqual(v_ok.stage_mask, 0x1F)
        v_risk = tab.run_scenario(risk_milli=113)
        self.assertFalse(v_risk.approved)
        v_conf = tab.run_scenario(confidence_milli=860)
        self.assertFalse(v_conf.approved)
        rc_tamper = tab.inject_tamper_and_check(8)
        self.assertNotEqual(rc_tamper, 0)


if __name__ == "__main__":
    unittest.main()

