import unittest
from kaan_havset_bridge import HavsetRcsInput
from kaan_kizilelma_wingman import (
    KizilelmaCoordinator,
    STAGE_BUS,
    STAGE_MASK_ALL,
    STAGE_SENSOR_HMD,
    verify_step_chain,
)
from kaan_swarm_failover_bridge import SwarmNodeState


class TestKaanFailClosedMatrix(unittest.TestCase):
    def test_dual_node_loss_and_stage_bitmasks(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(0, 0, 144, 0, 12, 990, 0)
        kiz_bad = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 350, 55)
        anka_bad = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 10)
        s1 = coord.step(rcs_in, kiz_bad, anka_bad)
        self.assertFalse(s1.mission_approved)
        self.assertEqual(s1.dispatch.selected_node_id, 0)
        self.assertEqual(s1.dispatch.selected_callsign, "NONE")
        self.assertEqual(s1.dispatch.reason_code, 4)
        ok_node = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 700, 55)
        backup_ok = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 55)
        s2 = coord.step(rcs_in, ok_node, backup_ok, bus_ok=False)
        self.assertFalse(s2.mission_approved)
        self.assertEqual(s2.stage_mask, STAGE_MASK_ALL & ~STAGE_BUS)
        s3 = coord.step(rcs_in, ok_node, backup_ok, sensor_hmd_ok=False)
        self.assertFalse(s3.mission_approved)
        self.assertEqual(s3.stage_mask, STAGE_MASK_ALL & ~STAGE_SENSOR_HMD)
        self.assertTrue(verify_step_chain([s1, s2, s3]))


if __name__ == "__main__":
    unittest.main()
