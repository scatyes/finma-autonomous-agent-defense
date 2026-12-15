import unittest
from kaan_e2e_pipeline import run_batch

class TestKaanE2EPipeline(unittest.TestCase):
    def test_batch_nominal_and_spike_rejection(self):
        samples = [144, 149, 158, 413, 143, 142, 151, 149]
        outcomes, fdr = run_batch(samples, primary_ew_milli=620)
        self.assertEqual(len(outcomes), 8)
        self.assertEqual(fdr.count, 8)
        self.assertFalse(outcomes[3].gate_approved)
        self.assertEqual(outcomes[3].assigned_callsign, "NONE")
        self.assertEqual(outcomes[0].assigned_callsign, "KIZILELMA-01")

    def test_batch_failover_under_ew_jamming(self):
        outcomes, _ = run_batch([144, 149], primary_ew_milli=250)
        self.assertTrue(all(o.gate_approved for o in outcomes))
        self.assertTrue(all(o.failover_used for o in outcomes))
        self.assertTrue(all(o.assigned_callsign == "ANKA-3-02" for o in outcomes))

if __name__ == "__main__":
    unittest.main()
