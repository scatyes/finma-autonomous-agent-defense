import unittest
from kaan_fdr_bridge import FdrRingBuffer
from kaan_swarm_failover_bridge import SwarmNodeState, select_wingman_node

class TestKaanSwarmFailover(unittest.TestCase):
    def test_nominal_keeps_primary_kizilelma(self):
        p = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 780, 55)
        b = SwarmNodeState(2, "ANKA-3-02", 990, 14, 720, 62)
        dec = select_wingman_node(p, b)
        self.assertTrue(dec.approved)
        self.assertFalse(dec.failover_used)
        self.assertEqual(dec.selected_callsign, "KIZILELMA-01")

    def test_ew_jamming_triggers_backup_failover(self):
        fdr = FdrRingBuffer()
        p = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 350, 55)
        b = SwarmNodeState(2, "ANKA-3-02", 990, 14, 650, 62)
        dec = select_wingman_node(p, b, fdr=fdr, rcs_milli=149, band=0)
        self.assertTrue(dec.approved)
        self.assertTrue(dec.failover_used)
        self.assertEqual(dec.selected_callsign, "ANKA-3-02")
        self.assertEqual(dec.reason_code, 3)
        self.assertEqual(fdr.latest().effective_rcs_milli, 149)

    def test_both_nodes_invalid_rejects_safely(self):
        p = SwarmNodeState(1, "KIZILELMA-01", 992, 12, 200, 55)
        b = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 10)
        dec = select_wingman_node(p, b)
        self.assertFalse(dec.approved)
        self.assertEqual(dec.selected_node_id, 0)
        self.assertEqual(dec.reason_code, 4)

if __name__ == "__main__":
    unittest.main()
