import unittest
from kaan_integration.kaan_rtos_mission_bridge import CoreFrameC, KaanRtosMissionBridge, RcsBudgetSampleC, RtosWingmanNodeC, UnifiedCycleInputC, build_arinc429_word

def _nominal_core(confidence_milli: int = 992, risk_milli: int = 8) -> UnifiedCycleInputC:
    rcs = RcsBudgetSampleC(12000, 0, 90, 70, 40, risk_milli, confidence_milli, 1)
    frame = CoreFrameC(0x1234, 1, confidence_milli, risk_milli, 350, 1100, rcs)
    return UnifiedCycleInputC(frame, 1, 1, False, False, True)

class TestKaanRtosMissionBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bridge = KaanRtosMissionBridge()
        cls.cmd_ok = (5 << 11) | (1 << 10) | (2 << 5) | 1
        cls.sts_ok = 5 << 11
        cls.valid_bus = [cls.cmd_ok, 0x2468, cls.sts_ok]
        cls.valid_a429 = build_arinc429_word(0x10, 0x555, ssm=3, valid_parity=True)
        cls.fleet = [RtosWingmanNodeC(11, 1, 80, 90, 950, 992), RtosWingmanNodeC(12, 2, 75, 50, 900, 860)]

    def test_nominal_dual_bus_cycle(self) -> None:
        v = self.bridge.execute_cycle(self.valid_bus, _nominal_core(), 1, self.fleet, arinc429_word=self.valid_a429)
        self.assertTrue(v.approved)
        self.assertEqual(v.status, 0)
        self.assertEqual(v.arinc429_rc, 0)
        self.assertEqual(v.stage_mask, 0x1F)
        self.assertEqual(v.assigned_unit_id, 11)

    def test_arinc429_parity_and_ssm_rejected(self) -> None:
        v1 = self.bridge.execute_cycle(self.valid_bus, _nominal_core(), 1, self.fleet, arinc429_word=build_arinc429_word(0x10, 0x555, ssm=3, valid_parity=False))
        self.assertFalse(v1.approved)
        self.assertEqual(v1.status, 5)
        v2 = self.bridge.execute_cycle(self.valid_bus, _nominal_core(), 1, self.fleet, arinc429_word=build_arinc429_word(0x10, 0x555, ssm=0, valid_parity=True))
        self.assertFalse(v2.approved)
        self.assertEqual(v2.status, 5)

    def test_860_milli_confidence_stops_before_swarm(self) -> None:
        v = self.bridge.execute_cycle(self.valid_bus, _nominal_core(confidence_milli=860), 1, self.fleet)
        self.assertFalse(v.approved)
        self.assertEqual(v.status, 3)
        self.assertEqual(v.core_status, 3)

if __name__ == "__main__":
    unittest.main()
