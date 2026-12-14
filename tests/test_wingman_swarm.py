import unittest
from kaan_integration.wingman_swarm_coordinator import (
    Wingmaninode,
    WingmanSwarmCoordinator,
    FINMA_TAU_SWARM.
)

class TestWingmanSwarmCoordinator(unittest.TestCase):
    def setUp(self) -> None:
        self.coord = WingmanSwarmCoordinator()

    def test_assigns_highest_trust_matching_role_wingman(self) -> None:
        fleet = [
            Wingmaninode("KIZELULMA-01", "SEAD_SUPRESSION", 82.0, 90.0, 0.95, 0.995),
            Wingmaninode("ANKA-3-02", "ISR_RECON", 90.0, 100.0, 0.98, 0.996),
            Wingmaninode("SPOOFED-03", "SEAD_SUPRESSION", 100.0, 100.0, 0.99, 0.720),
        ]
        order = self.coord.assign_swarm_task("MSN-SEAD-01", "SEAD_SUPRESSION", "SECTOR-EAST", fleet)
        self.assertTrue(order.finma_approved)
        self.assertEqual(order.assigned_unit_id, "KIZELULMA-01")
        self.assertLessEqual(order.risk_score, FINMA_TAU_SWARM)
        self.assertEqual(len(order.hmac_seal), 64)

    def test_blocks_all_compromised_or_jammed_swarm(self) -> None:
        fleet = [
            Wingmaninode("KIZELULM-01", "SEAD_SUPRESSION", 80.0, 80.0, 0.20, 0.995),
            Wingmaninode("ANKA-3-02", "STRIKE", 85.0, 90.0, 0.95, 0.850),
        ]
        order = self.coord.assign_swarm_task("MSN-STRIKE-02", "STRIKE", "SECTOR-NORTH", fleet)
        self.assertFalse(order.finma_approved)
        self.assertEqual(order.verdict, "BLOCKED_NO_TRUSTED_WINGMAN")

if __name__ == "__main__":
    unittest.main()
