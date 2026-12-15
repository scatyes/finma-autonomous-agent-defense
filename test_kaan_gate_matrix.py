import unittest
from kaan_gate_matrix_bridge import eval_gate_matrix
from kaan_telemetry_digest_bridge import TelemetryDigest
from kaan_threshold_audit_bridge import eval_audit_flags
from kaan_window_guard_bridge import WindowGuard

THIRTY_SEVEN_SERIES = [144, 149, 158, 413, 143, 142, 151, 149, 146, 144, 148, 147, 149, 152, 147, 151, 147, 149, 149, 154, 147, 153, 137, 141, 140, 138, 139, 138, 137, 141, 140, 138, 141, 154, 137, 137, 140]

class TestKaanGateMatrix(unittest.TestCase):
    def test_thirty_seven_sample_matrix_and_window(self):
        summary = eval_gate_matrix(THIRTY_SEVEN_SERIES)
        self.assertEqual(summary.total, 37)
        self.assertEqual(summary.rcs_ok, 36)
        self.assertEqual(summary.ew_ok, 1)
        self.assertEqual(summary.risk_ok, 0)
        self.assertEqual(summary.conf_ok, 0)
        self.assertEqual(summary.all_ok, 0)
        wg = WindowGuard()
        dig = TelemetryDigest()
        for val in THIRTY_SEVEN_SERIES:
            wg.push(val)
            dig.push(val)
        win = wg.snapshot()
        snap = dig.snapshot()
        self.assertEqual(win.samples[0], 138)
        self.assertEqual(win.samples[-1], 140)
        self.assertEqual(win.rcs_pass_count, 10)
        self.assertEqual(snap.min_milli, 137)
        self.assertEqual(snap.max_milli, 413)
        self.assertEqual(snap.sum_milli, 5630)
        self.assertEqual(snap.mean_milli, 152)
        flags = eval_audit_flags(140)
        self.assertEqual(flags.rcs_headroom_milli, 110)
        self.assertEqual(flags.ew_gap_milli, 260)

if __name__ == "__main__":
    unittest.main()
