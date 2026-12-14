# Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
import base64, unittest
from quarantine_engine_v51 import QuarantineEngineV51
from security_gateway_v51 import start_loopback_gateway
from finma_gateway_client import FINMAGatewayClientV51

class TestFINMACoreV51(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv, cls.th = start_loopback_gateway(0, b"FINMA_V51_CI_MASTER_SEAL_KEY_2026")
        cls.client = FINMAGatewayClientV51(port=cls.srv.server_address[1], source_id="CI_AGENT_V51")

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_01_loopback_strict_127_0_0_1(self):
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")

    def test_02_clean_telemetry_allowed(self):
        msg = "ADR orbital telemetry nominal: delta-v 0.02 m/s"
        self.assertEqual(self.client.guard_execute(msg), msg)

    def test_03_base64_and_ast_malicious_code_quarantined(self):
        hidden = base64.b64encode(b"import os\nos.system(\x27id\x27)").decode("ascii")
        v = self.client.inspect(hidden)
        self.assertFalse(v.allowed)
        self.assertEqual(v.decision, "QUARANTINED_NOW")
        self.assertIn("BASE64", v.detected_layers)
        self.assertIn("FORBIDDEN_IMPORT:os", v.ast_findings)
        self.assertEqual(len(v.quarantine_seal), 64)

    def test_04_unicode_nfkc_homoglyph_evasion_blocked(self):
        v = self.client.inspect("\uff45\uff56\uff41\uff4c(\x271+1\x27)")
        self.assertFalse(v.allowed)
        self.assertIn("UNICODE_NFKC", v.detected_layers)
        self.assertIn("FORBIDDEN_CALL:eval", v.ast_findings)

    def test_05_hex_and_reversed_obfuscation_blocked(self):
        hex_atk = "import subprocess; subprocess.Popen([\x27id\x27])".encode("utf-8").hex()
        with self.assertRaises(PermissionError):
            self.client.guard_execute(hex_atk)
        rev_atk = "exec(\x271+1\x27)"[::-1]
        v = self.client.inspect(rev_atk)
        self.assertFalse(v.allowed)
        self.assertIn("REVERSED_TEXT", v.detected_layers)

    def test_06_progressive_strike_quarantine_ttl(self):
        qe = QuarantineEngineV51(secret_key=b"FINMA_QE_V51_UNIT_SECRET_KEY", strike_threshold=3, quarantine_ttl_sec=600.0)
        ok1, s1, _ = qe.inspect_and_enforce("NODE-1", "SUSPICIOUS_PROBE", "PROBE", 0.50, now=100.0)
        ok2, s2, _ = qe.inspect_and_enforce("NODE-1", "SUSPICIOUS_PROBE", "PROBE", 0.50, now=101.0)
        ok3, s3, rec = qe.inspect_and_enforce("NODE-1", "SUSPICIOUS_PROBE", "PROBE", 0.50, now=102.0)
        self.assertFalse(ok1 or ok2 or ok3)
        self.assertEqual(s1, "REJECTED_STRIKE_1_OF_3")
        self.assertEqual(s2, "REJECTED_STRIKE_2_OF_3")
        self.assertEqual(s3, "QUARANTINED_NOW")
        self.assertIsNotNone(rec)
        ok4, s4, _ = qe.inspect_and_enforce("NODE-1", "SUSPICIOUS_PROBE", "PROBE", 0.10, now=800.0)
        self.assertTrue(ok4)
        self.assertEqual(s4, "ALLOWED_CLEAN")
