import ctypes
import unittest
from kaan_core_ext_bridge import (
    CHavsetRcsInput,
    CHavsetRcsResult,
    CSwarmNode,
    CFailoverDecision,
    eval_havset_auto,
    select_wingman_auto,
)
from kaan_havset_bridge import HavsetRcsInput
from kaan_swarm_failover_bridge import SwarmNodeState

class TestKaanAbiAndBounds(unittest.TestCase):
    def test_ctypes_struct_sizes(self):
        self.assertGreaterEqual(ctypes.sizeof(CHavsetRcsInput), 25)
        self.assertGreaterEqual(ctypes.sizeof(CHavsetRcsResult), 6)
        self.assertGreaterEqual(ctypes.sizeof(CSwarmNode), 17)
        self.assertEqual(ctypes.sizeof(CFailoverDecision), 4)

    def test_havset_exact_boundaries(self):
        ok = eval_havset_auto(HavsetRcsInput(0, 0, 250, 0, 19, 985, 0))
        self.assertTrue(ok.approved)
        self.assertEqual(ok.reason_code, 0)
        bad_conf = eval_havset_auto(HavsetRcsInput(0, 0, 100, 0, 19, 984, 0))
        self.assertEqual(bad_conf.reason_code, 1)
        bad_risk = eval_havset_auto(HavsetRcsInput(0, 0, 100, 0, 20, 985, 0))
        self.assertEqual(bad_risk.reason_code, 2)
        bad_rcs = eval_havset_auto(HavsetRcsInput(0, 0, 251, 0, 19, 985, 0))
        self.assertEqual(bad_rcs.reason_code, 3)

    def test_swarm_exact_boundaries(self):
        backup = SwarmNodeState(2, "ANKA-3-02", 985, 19, 400, 15)
        primary_ok = SwarmNodeState(1, "KIZILELMA-01", 985, 19, 400, 15)
        dec_ok = select_wingman_auto(primary_ok, backup)
        self.assertTrue(dec_ok.approved)
        self.assertFalse(dec_ok.failover_used)
        self.assertEqual(dec_ok.selected_callsign, "KIZILELMA-01")
        primary_low_link = SwarmNodeState(1, "KIZILELMA-01", 985, 19, 399, 15)
        dec_fb = select_wingman_auto(primary_low_link, backup)
        self.assertTrue(dec_fb.approved)
        self.assertTrue(dec_fb.failover_used)
        self.assertEqual(dec_fb.selected_callsign, "ANKA-3-02")

if __name__ == "__main__":
    unittest.main()
