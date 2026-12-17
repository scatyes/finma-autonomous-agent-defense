import unittest
from kaan_core_skeleton import CoreFrame, kaan_core_step
from kaan_rcs_budget_bridge import RcsBudgetSample

def _nominal_frame(**overrides):
    rcs = overrides.pop("rcs", RcsBudgetSample(12000, 0, 100, 180, 90, 9, 990, True))
    base = dict(
        raw_bus_word=0x1234,
        parity_ok=True,
        confidence_milli=990,
        risk_milli=9,
        sensor_div_mdeg=400,
        door_ms=1200,
        rcs=rcs,
    )
    base.update(overrides)
    return CoreFrame(**base)

class TestKaanCoreSkeleton(unittest.TestCase):
    def test_nominal_passes_all_five_stages(self):
        d = kaan_core_step(_nominal_frame())
        self.assertTrue(d.approved)
        self.assertEqual(d.status, "CORE_OK")
        self.assertEqual(d.stage_mask, 0x1F)

    def test_poison_word_stops_at_bus_stage(self):
        d = kaan_core_step(_nominal_frame(raw_bus_word=0xDEAD))
        self.assertFalse(d.approved)
        self.assertEqual(d.status, "CORE_REJECT_BUS")
        self.assertEqual(d.stage_mask, 0x00)

    def test_risk_113_milli_stops_at_finma_gate(self):
        d = kaan_core_step(_nominal_frame(risk_milli=113))
        self.assertFalse(d.approved)
        self.assertEqual(d.status, "CORE_REJECT_RISK")
        self.assertEqual(d.stage_mask, 0x01)

    def test_spoof_and_door_limits_enforced(self):
        self.assertEqual(kaan_core_step(_nominal_frame(sensor_div_mdeg=1501)).status, "CORE_REJECT_SPOOF")
        self.assertEqual(kaan_core_step(_nominal_frame(door_ms=1801)).status, "CORE_REJECT_IWB_DOOR")

    def test_confidence_860_milli_stops_at_finma_gate(self):
        d = kaan_core_step(_nominal_frame(confidence_milli=860))
        self.assertFalse(d.approved)
        self.assertEqual(d.status, "CORE_REJECT_CONFIDENCE")
        self.assertEqual(d.stage_mask, 0x01)

if __name__ == "__main__":
    unittest.main()
