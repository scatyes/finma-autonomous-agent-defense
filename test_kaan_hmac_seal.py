import unittest
from kaan_hmac_seal_bridge import SealFrame, make_seal_frame, verify_seal_frame

class TestKaanHmacSeal(unittest.TestCase):
    def test_valid_and_tampered_frame(self):
        key = 0x20261215
        frame = make_seal_frame(key, 31, 140, True, 0)
        self.assertTrue(verify_seal_frame(key, frame))
        tampered = SealFrame(frame.seq, 141, frame.approved, frame.reason_code, frame.tag)
        self.assertFalse(verify_seal_frame(key, tampered))
        self.assertFalse(verify_seal_frame(key + 1, frame))

if __name__ == "__main__":
    unittest.main()
