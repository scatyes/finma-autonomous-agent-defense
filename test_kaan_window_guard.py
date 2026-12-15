import unittest
from kaan_telemetry_digest_bridge import TelemetryDigest
from kaan_threshold_audit_bridge import eval_audit_flags
from kaan_window_guard_bridge import WindowGuard

THIRTEEN_SERIES = [144, 149, 158, 413, 143, 142, 151, 149, 146, 144, 148, 147, 149]

class TestKaanWindowGuard(unittest.TestCase):
    def test_thirteen_sample_window_rollover(self):
        wg = WindowGuard()
        for val in THIRTEEN_SERIES:
            wg.push(val)
        snap = wg.snapshot()
        self.assertEqual(snap.count, 10)
        self.assertEqual(snap.samples[0], 413)
        self.assertEqual(snap.samples[-1], 149)
        self.assertEqual(snap.rcs_pass_count, 9)
        self.assertEqual(snap.rcs_reject_count, 1)

    def test_thirteen_sample_digest_and_audit(self):
        dig = TelemetryDigest()
        for val in THIRTEEN_SERIES:
            dig.push(val)
        snap = dig.snapshot()
        self.assertEqual(snap.sample_count, 13)
        self.assertEqual(snap.min_milli, 142)
        self.assertEqual(snap.max_milli, 413)
        self.assertEqual(snap.sum_milli, 2183)
        self.assertEqual(snap.mean_milli, 167)
        self.assertEqual(snap.rcs_pass_count, 12)
        self.assertEqual(snap.ew_pass_count, 1)
        flags = eval_audit_flags(149)
        self.assertTrue(flags.rcs_ok)
        self.assertFalse(flags.ew_ok)
        self.assertEqual(flags.rcs_headroom_milli, 101)
        self.assertEqual(flags.ew_gap_milli, 251)

if __name__ == "__main__":
    unittest.main()
