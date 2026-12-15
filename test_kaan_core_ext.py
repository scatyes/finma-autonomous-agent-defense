import unittest
from kaan_core_ext_bridge import eval_havset_auto, select_wingman_auto
from kaan_fdr_bridge import FdrRingBuffer
from kaan_havset_bridge import HavsetRcsInput
from kaan_swarm_failover_bridge import SwarmNodeState

SERIES_MILLI = [144, 149, 158, 413, 143, 142, 151, 149]

class TestKaanCoreExtSeries(unittest.TestCase):
    def test_eight_sample_series_rcs_and_fdr(self):
        ring = FdrRingBuffer()
        approvals = []
        for val in SERIES_MILLI:
            res = eval_havset_auto(HavsetRcsInput(0, 0, val, 0, 12, 992, 0))
            ring.push_result(res, 0)
            approvals.append(res.approved)
        self.assertEqual(approvals, [True, True, True, False, True, True, True, True])
        self.assertEqual([r.effective_rcs_milli for r in ring.ordered()], SERIES_MILLI)

    def test_eight_sample_series_ew_failover(self):
        backup = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        selected = []
        for ew in SERIES_MILLI:
            primary = SwarmNodeState(1, "KIZILELMA-01", 992, 12, ew, 55)
            dec = select_wingman_auto(primary, backup)
            selected.append(dec.selected_callsign)
        self.assertEqual(
            selected,
            [
                "ANKA-3-02", "ANKA-3-02", "ANKA-3-02", "KIZILELMA-01",
                "ANKA-3-02", "ANKA-3-02", "ANKA-3-02", "ANKA-3-02",
            ],
        )

if __name__ == "__main__":
    unittest.main()
