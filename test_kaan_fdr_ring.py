import unittest
from kaan_fdr_bridge import FdrRingBuffer, KAAN_FDR_CAPACITY
from kaan_havset_bridge import HavsetRcsInput

class TestKaanFdrRing(unittest.TestCase):
    def test_eval_and_log_records_nominal_and_reject(self):
        ring = FdrRingBuffer()
        res_ok, rec_ok = ring.eval_and_log(HavsetRcsInput(1200, 1000, 110, 80, 12, 992, 0))
        res_bad, rec_bad = ring.eval_and_log(HavsetRcsInput(6000, 2000, 130, 70, 10, 995, 3))
        self.assertTrue(res_ok.approved)
        self.assertEqual(rec_ok.seq, 1)
        self.assertFalse(res_bad.approved)
        self.assertEqual(rec_bad.reason_code, 3)
        self.assertEqual(ring.latest(), rec_bad)

    def test_ring_wrap_around_keeps_latest_capacity(self):
        ring = FdrRingBuffer()
        for _ in range(KAAN_FDR_CAPACITY + 5):
            ring.eval_and_log(HavsetRcsInput(0, 0, 100, 20, 10, 990, 0))
        items = ring.ordered()
        self.assertEqual(len(items), KAAN_FDR_CAPACITY)
        self.assertEqual(items[0].seq, 6)
        self.assertEqual(items[-1].seq, KAAN_FDR_CAPACITY + 5)

if __name__ == "__main__":
    unittest.main()
