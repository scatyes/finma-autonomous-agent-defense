import unittest
from kaan_integration.kaan_rtos_mission_bridge import (
    CoreFrameC,
    KaanRtosMissionBridge,
    RcsBudgetSampleC,
    RtosWingmanNodeC,
    UnifiedCycleInputC,
)


def _nominal_core(confidence_milli: int = 992, risk_milli: int = 8) -> UnifiedCycleInputC:
    rcs = RcsBudgetSampleC(
        aspect_mdeg=12000,
        band=0,
        base_rcs_milli=90,
        bay_delta_milli=70,
        emitter_leak_milli=40,
        risk_milli=risk_milli,
        confidence_milli=confidence_milli,
        emcon_active=1,
    )
    frame = CoreFrameC(
        raw_bus_word=0x1234,
        parity_ok=1,
        confidence_milli=confidence_milli,
        risk_milli=risk_milli,
        sensor_div_mdeg=350,
        door_ms=1100,
        rcs=rcs,
    )
    return UnifiedCycleInputC(
        core_frame=frame,
        flight_mode=1,
        target_partition=1,
        write_request=False,
        datalink_lost=False,
        ast_signature_clean=True,
    )


class TestKaanRtosMissionBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bridge = KaanRtosMissionBridge()
        cls.cmd_ok = (5 << 11) | (1 << 10) | (2 << 5) | 1
        cls.sts_ok = 5 << 11
        cls.valid_bus = [cls.cmd_ok, 0x2468, cls.sts_ok]
        cls.fleet = [
            RtosWingmanNodeC(11, 1, 80, 90, 950, 992),
            RtosWingmanNodeC(12, 2, 75, 50, 900, 860),
        ]

    def test_nominal_end_to_end_cycle(self) -> None:
        v = self.bridge.execute_cycle(self.valid_bus, _nominal_core(), 1, self.fleet)
        self.assertTrue(v.approved)
        self.assertEqual(v.status, 0)
        self.assertEqual(v.stage_mask, 0x1F)
        self.assertEqual(v.assigned_unit_id, 11)
        self.assertTrue(v.swarm_approved)

    def test_860_milli_confidence_stops_before_swarm(self) -> None:
        v = self.bridge.execute_cycle(
            self.valid_bus, _nominal_core(confidence_milli=860), 1, self.fleet
        )
        self.assertFalse(v.approved)
        self.assertEqual(v.status, 3)
        self.assertEqual(v.core_status, 3)
        self.assertEqual(v.stage_mask, 0x01)

    def test_poison_bus_0xdead_rejected(self) -> None:
        poison_bus = [self.cmd_ok, 0xDEAD, self.sts_ok]
        v = self.bridge.execute_cycle(poison_bus, _nominal_core(), 1, self.fleet)
        self.assertFalse(v.approved)
        self.assertIn(v.status, (2, 3))


if __name__ == "__main__":
    unittest.main()