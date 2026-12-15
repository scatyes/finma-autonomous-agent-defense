import unittest
from kaan_core_ext_bridge import (
    NativeFdrRing,
    eval_havset_auto,
    select_wingman_auto,
)
from kaan_havset_bridge import HavsetRcsInput
from kaan_swarm_failover_bridge import SwarmNodeState

SERIES_MILLI = [
    144, 149, 158, 413, 143, 142, 151, 149, 146, 144,
    148, 147, 149, 152, 147, 151, 147, 149, 149, 154,
    147, 153, 137, 141, 140, 138, 139, 138, 137, 141,
    140, 138, 141, 154, 137, 137, 140, 144,
]


class TestKaanCoreExtSeries(unittest.TestCase):
    def test_series_38_rcs_and_native_fdr(self):
        ring = NativeFdrRing()
        approvals = []
        for val in SERIES_MILLI:
            res = eval_havset_auto(HavsetRcsInput(0, 0, val, 0, 12, 990, 0))
            ring.push_result(res, 0)
            approvals.append(res.approved)
        self.assertEqual(len(SERIES_MILLI), 38)
        self.assertEqual(sum(SERIES_MILLI), 5774)
        self.assertEqual(sum(approvals), 37)
        self.assertFalse(approvals[3])
        self.assertEqual(ring.count, 38)
        last = ring.latest()
        self.assertIsNotNone(last)
        self.assertEqual(last.seq, 38)
        self.assertEqual(last.effective_rcs_milli, 144)

    def test_native_fdr_wrap_around_64(self):
        ring = NativeFdrRing()
        for i in range(69):
            res = eval_havset_auto(HavsetRcsInput(0, 0, 100 + i, 0, 12, 990, 0))
            ring.push_result(res, 0)
        self.assertEqual(ring.count, 64)
        last = ring.latest()
        self.assertIsNotNone(last)
        self.assertEqual(last.seq, 69)
        self.assertEqual(last.effective_rcs_milli, 168)

    def test_series_38_ew_failover(self):
        backup = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        selected = []
        for ew in SERIES_MILLI:
            primary = SwarmNodeState(1, "KIZILELMA-01", 992, 12, ew, 55)
            dec = select_wingman_auto(primary, backup)
            selected.append(dec.selected_callsign)
        self.assertEqual(selected.count("KIZILELMA-01"), 1)
        self.assertEqual(selected.count("ANKA-3-02"), 37)
        self.assertEqual(selected[3], "KIZILELMA-01")


if __name__ == "__main__":
    unittest.main()
