import unittest
from kaan_telemetry_digest_bridge import TelemetryDigest

TEN_SERIES = [144, 149, 158, 413, 143, 142, 151, 149, 146, 144]

class TestKaanTelemetryDigest(unittest.TestCase):
    def test_ten_sample_series_digest(self):
        dig = TelemetryDigest()
        for val in TEN_SERIES:
            dig.push(val)
        snap = dig.snapshot()
        self.assertEqual(snap.sample_count, 10)
        self.assertEqual(snap.min_milli, 142)
        self.assertEqual(snap.max_milli, 413)
        self.assertEqual(snap.sum_milli, 1739)
        self.assertEqual(snap.mean_milli, 173)
        self.assertEqual(snap.rcs_pass_count, 9)
        self.assertEqual(snap.ew_pass_count, 1)
        self.assertEqual(snap.risk_pass_count, 0)
        self.assertEqual(snap.conf_pass_count, 0)
        self.assertNotEqual(snap.fnv1a_hash, 0)

    def test_deterministic_hash_repeatability(self):
        d1 = TelemetryDigest()
        d2 = TelemetryDigest()
        for val in TEN_SERIES:
            d1.push(val)
            d2.push(val)
        self.assertEqual(d1.snapshot(), d2.snapshot())

if __name__ == "__main__":
    unittest.main()
