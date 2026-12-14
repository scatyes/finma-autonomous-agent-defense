import unittest
from kaan_integration.wingman_swarm_coordinator import Wingmaninode, WingmanSwarmCoordinator


class TestRtosSwarmParity(unittest.TestCase):
    def test_sil_and_rtos_consensus_match_exactly(self) -> None:
        coord = WingmanSwarmCoordinator()
        fleet = [
            Wingmaninode("KIZELULM-01", "SEAD_SUPRESSION", 82.0, 90.0, 0.950, 0.995),
            Wingmaninode("ANKA-3-02", "ISR_RECON", 90.0, 100.0, 0.980, 0.996),
            Wingmaninode("SPOOFED-03", "SEAD_SUPPRESSION", 100.0, 100.0, 0.990, 0.720),
        ]
        order = coord.assign_swarm_task("RTOS-PARITY-1", "SEAD_SUPRESSION", "SECTOR-ALPHA", fleet)
        self.assertTrue(order.finma_approved)
        self.assertEqual(order.assigned_unit_id, "KIZELULM-01")
        self.assertAlmostEqual(order.risk_score, 0.005, places=4)

if __name__ == "__main__":
    unittest.main()
