import unittest
from kaan_havset_bridge import HavsetRcsInput
from kaan_kizilelma_wingman import KizilelmaCoordinator
from kaan_swarm_failover_bridge import SwarmNodeState


class TestKizilelmaCoordinator(unittest.TestCase):
    def test_nominal_keeps_kizilelma_primary(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(1200, 1000, 110, 80, 12, 990, 0)
        kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 720, 65)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        res = coord.step(rcs_in, kizilelma, anka)
        self.assertTrue(res.mission_approved)
        self.assertEqual(res.dispatch.selected_callsign, "KIZILELMA-01")
        self.assertFalse(res.dispatch.failover_used)
        self.assertEqual(res.fdr_seq, 1)

    def test_ew_drop_hands_over_to_anka_backup(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(0, 0, 144, 0, 12, 990, 0)
        kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 144, 55)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        res = coord.step(rcs_in, kizilelma, anka)
        self.assertTrue(res.mission_approved)
        self.assertEqual(res.dispatch.selected_callsign, "ANKA-3-02")
        self.assertTrue(res.dispatch.failover_used)
        self.assertEqual(res.dispatch.reason_code, 3)

    def test_rcs_exceeded_blocks_mission(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(0, 0, 413, 0, 12, 990, 0)
        kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 413, 55)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        res = coord.step(rcs_in, kizilelma, anka)
        self.assertFalse(res.mission_approved)
        self.assertEqual(res.rcs.reason_code, 3)


if __name__ == "__main__":
    unittest.main()
