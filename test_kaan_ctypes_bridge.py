import unittest
from kaan_c_ctypes_bridge import (
    KaanCtypesBridge,
    ROLE_SEAD_SUPPRESSION,
    ROLE_ISR_RECON,
    BUS_ERR_INJECTION_BLOCKED,
)

class TestKaanCtypesBridge(unittest.TestCase):
    def setUp(self):
        self.bridge = KaanCtypesBridge()

    def test_mil1553_packet_injection_block(self):
        res_bad = self.bridge.decode_mil1553_packet([0x0822, 0xDEAD, 0x0800])
        self.assertEqual(res_bad["rc"], BUS_ERR_INJECTION_BLOCKED)
        self.assertFalse(res_bad["finma_approved"])

    def test_arinc429_word_parity(self):
        res = self.bridge.decode_arinc429_word(0x60000001)
        self.assertTrue(res["odd_parity_ok"])

    def test_rtos_swarm_task_assignment(self):
        fleet = [
            {"unit_id": 1, "role": ROLE_SEAD_SUPPRESSION, "fuel_pct": 85, "ammo_pct": 90, "link_milli": 950, "trust_milli": 994},
            {"unit_id": 2, "role": ROLE_ISR_RECON, "fuel_pct": 90, "ammo_pct": 50, "link_milli": 920, "trust_milli": 991},
        ]
        order = self.bridge.assign_swarm_task(ROLE_SEAD_SUPPRESSION, fleet)
        self.assertTrue(order["finma_approved"])
        self.assertEqual(order["assigned_unit_id"], 1)

if __name__ == "__main__":
    unittest.main(verbosity=2)