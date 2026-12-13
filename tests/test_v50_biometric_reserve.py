import unittest
from src.biometric_reserve_v50 import BiometricReserveVaultV50, VERSION


class TestBiometricReserveV50(unittest.TestCase):
    def setUp(self):
        self.vault = BiometricReserveVaultV50("FINMA_V50_SOVEREIGN_MASTER_SEED_2026")
        self.bio = "a" * 64

    def test_01_version_parity(self):
        self.assertEqual(VERSION, "5.0.0")

    def test_02_issue_and_verify_once(self):
        tok = self.vault.issue_reserve_token("OP_ENGIN", self.bio, timestamp=1700000000)
        self.assertEqual(tok["status"], "ISSUED")
        res = self.vault.verify_reserve_token(tok, self.bio, now_ts=1700000005)
        self.assertTrue(res["valid"])

    def test_03_replay_attack_blocked(self):
        tok = self.vault.issue_reserve_token("OP_ENGIN", self.bio, timestamp=1700000000)
        self.vault.verify_reserve_token(tok, self.bio, now_ts=1700000001)
        replay = self.vault.verify_reserve_token(tok, self.bio, now_ts=1700000002)
        self.assertFalse(replay["valid"])
        self.assertEqual(replay["reason"], "REPLAY_DETECTED")

    def test_04_temporal_drift_blocked(self):
        tok = self.vault.issue_reserve_token("OP_ENGIN", self.bio, timestamp=1700000000)
        res = self.vault.verify_reserve_token(tok, self.bio, now_ts=1700000100)
        self.assertFalse(res["valid"])
        self.assertEqual(res["reason"], "TEMPORAL_DRIFT_EXCEEDED")

    def test_05_tampered_biometric_hash_blocked(self):
        tok = self.vault.issue_reserve_token("OP_ENGIN", self.bio, timestamp=1700000000)
        res = self.vault.verify_reserve_token(tok, "b" * 64, now_ts=1700000001)
        self.assertFalse(res["valid"])
        self.assertEqual(res["reason"], "SIGNATURE_MISMATCH")


if __name__ == "__main__":
    unittest.main()