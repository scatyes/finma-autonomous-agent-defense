import unittest
from kaan_core_adapter import evaluate_and_seal

KEY = b"kaan-finma-v5-test-key"

def _sample(**overrides):
    base = {
        "raw_bus_word": 0x1234,
        "parity_ok": True,
        "confidence_milli": 990,
        "risk_milli": 9,
        "sensor_div_mdeg": 400,
        "door_ms": 1200,
        "aspect_mdeg": 12000,
        "band": 0,
        "base_rcs_milli": 100,
        "bay_delta_milli": 180,
        "emitter_leak_milli": 90,
        "emcon_active": True,
    }
    base.update(overrides)
    return base

class TestKaanCoreAdapter(unittest.TestCase):
    def test_nominal_trace_sealed_and_deterministic(self):
        t1 = evaluate_and_seal(_sample(), KEY)
        t2 = evaluate_and_seal(_sample(), KEY)
        self.assertTrue(t1.decision.approved)
        self.assertEqual(t1.passed_stages, ("BUS", "FINMA", "SENSOR_HMD", "IWB", "RCS"))
        self.assertEqual(t1.hmac_sha256, t2.hmac_sha256)
        self.assertEqual(len(t1.hmac_sha256), 64)

    def test_risk_113_trace_stops_after_bus(self):
        t = evaluate_and_seal(_sample(risk_milli=113), KEY)
        self.assertFalse(t.decision.approved)
        self.assertEqual(t.decision.status, "CORE_REJECT_RISK")
        self.assertEqual(t.passed_stages, ("BUS",))

if __name__ == "__main__":
    unittest.main()
