import unittest
import kaan_core_ext_bridge as ext
from kaan_havset_bridge import HavsetRcsInput
from kaan_swarm_failover_bridge import SwarmNodeState


class TestKaanBoundaryGates(unittest.TestCase):
    def test_native_dll_exact_boundaries(self):
        self.assertTrue(ext.native_available())
        self.assertTrue(ext.eval_havset_auto(HavsetRcsInput(0, 0, 250, 0, 19, 985, 0)).approved)
        self.assertEqual(ext.eval_havset_auto(HavsetRcsInput(0, 0, 251, 0, 19, 985, 0)).reason_code, 3)
        self.assertEqual(ext.eval_havset_auto(HavsetRcsInput(0, 0, 250, 0, 20, 985, 0)).reason_code, 2)
        self.assertEqual(ext.eval_havset_auto(HavsetRcsInput(0, 0, 250, 0, 19, 984, 0)).reason_code, 1)
        anka = SwarmNodeState(2, "ANKA-3-02", 985, 19, 400, 15)
        kiz_ok = SwarmNodeState(1, "KIZILELMA-01", 985, 19, 400, 15)
        d_ok = ext.select_wingman_auto(kiz_ok, anka)
        self.assertEqual(d_ok.selected_callsign, "KIZILELMA-01")
        self.assertFalse(d_ok.failover_used)
        kiz_ew = SwarmNodeState(1, "KIZILELMA-01", 985, 19, 399, 15)
        d_ew = ext.select_wingman_auto(kiz_ew, anka)
        self.assertEqual(d_ew.selected_callsign, "ANKA-3-02")
        self.assertEqual(d_ew.reason_code, 3)
        kiz_fuel = SwarmNodeState(1, "KIZILELMA-01", 985, 19, 400, 14)
        d_fuel = ext.select_wingman_auto(kiz_fuel, anka)
        self.assertEqual(d_fuel.selected_callsign, "ANKA-3-02")
        self.assertEqual(d_fuel.reason_code, 4)


if __name__ == "__main__":
    unittest.main()
