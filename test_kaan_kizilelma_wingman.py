from dataclasses import replace
import unittest
from kaan_havset_bridge import HavsetRcsInput
from kaan_kizilelma_wingman import (
    KizilelmaCoordinator,
    STAGE_IWB,
    STAGE_MASK_ALL,
    verify_step_chain,
)
from kaan_swarm_failover_bridge import SwarmNodeState


class TestKizilelmaCoordinator(unittest.TestCase):
    def test_nominal_keeps_kizilelma_primary(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(1200, 1000, 110, 80, 12, 990, 0)
        kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 720, 65)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        res = coord.step(rcs_in, kizilelma, anka)
        self.assertTrue(res.mission_approved)
        self.assertEqual(res.stage_mask, STAGE_MASK_ALL)
        self.assertEqual(res.dispatch.selected_callsign, "KIZILELMA-01")
        self.assertFalse(res.dispatch.failover_used)
        self.assertEqual(res.fdr_seq, 1)
        self.assertEqual(len(res.seal_hex), 8)

    def test_ew_drop_hands_over_to_anka_backup(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(0, 0, 144, 0, 12, 990, 0)
        kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 144, 55)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        res = coord.step(rcs_in, kizilelma, anka)
        self.assertTrue(res.mission_approved)
        self.assertEqual(res.stage_mask, STAGE_MASK_ALL)
        self.assertEqual(res.dispatch.selected_callsign, "ANKA-3-02")
        self.assertTrue(res.dispatch.failover_used)
        self.assertEqual(res.dispatch.reason_code, 3)

    def test_fail_closed_when_iwb_gate_open(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(0, 0, 144, 0, 12, 990, 0)
        kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 720, 65)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        res = coord.step(rcs_in, kizilelma, anka, iwb_ok=False)
        self.assertFalse(res.mission_approved)
        self.assertEqual(res.stage_mask, STAGE_MASK_ALL & ~STAGE_IWB)

    def test_rcs_exceeded_blocks_mission(self):
        coord = KizilelmaCoordinator()
        rcs_in = HavsetRcsInput(0, 0, 413, 0, 12, 990, 0)
        kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 413, 55)
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        res = coord.step(rcs_in, kizilelma, anka)
        self.assertFalse(res.mission_approved)
        self.assertEqual(res.rcs.reason_code, 3)

    def test_fnv1a_chain_verification_detects_tamper(self):
        coord = KizilelmaCoordinator()
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        steps = []
        for val in (144, 149, 413):
            rcs_in = HavsetRcsInput(0, 0, val, 0, 12, 990, 0)
            kiz = SwarmNodeState(1, "KIZILELMA-01", 992, 12, val, 55)
            steps.append(coord.step(rcs_in, kiz, anka))
        self.assertTrue(verify_step_chain(steps))
        tampered = list(steps)
        tampered[1] = replace(tampered[1], seal_hex="DEADBEEF")
        self.assertFalse(verify_step_chain(tampered))


if __name__ == "__main__":
    unittest.main()
