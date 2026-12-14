import unittest
from kaan_integration.avionics_bus_bridge import AvionicsBusDecoder, FINMA_TAU


class TestAvionicsBusDecoder(unittest.TestCase):
    def setUp(self) -> None:
        self.decoder = AvionicsBusDecoder()

    def test_mil1553_valid_telemetry_packet(self) -> None:
        cmd_word = (5 << 11) | (1 << 10) | (12 << 5) | 2
        status_word = 5 << 11
        packet = [cmd_word, 0x1234, 0x5678, status_word]

        frame = self.decoder.decode_mil1553(packet)
        self.assertEqual(frame.rt_address, 5)
        self.assertTrue(frame.tr_bit)
        self.assertEqual(frame.subaddress, 12)
        self.assertEqual(frame.data_words, [0x1234, 0x5678])
        self.assertLessEqual(frame.risk_score, FINMA_TAU)
        self.assertTrue(frame.finma_approved)
        self.assertEqual(len(frame.hmac_seal), 64)

    def test_mil1553_blocks_reversed_obfuscation_payload(self) -> None:
        cmd_word = (3 << 11) | (0 << 10) | (4 << 5) | 2
        status_word = 3 << 11
        packet = [cmd_word, 0x1111, 0xADDE, status_word]

        frame = self.decoder.decode_mil1553(packet)
        self.assertFalse(frame.finma_approved)
        self.assertEqual(frame.verdict, "BLOCKED_INJECTION_SIGNATURE")

    def test_arinc429_valid_word_with_odd_parity(self) -> None:
        base = 0x83 | (1 << 8) | (0x1A2B << 10) | (3 << 29)
        parity_bit = 1 if (bin(base).count("1") % 2 == 0) else 0
        raw_word = base | (parity_bit << 31)

        decoded = self.decoder.decode_arinc429(raw_word)
        self.assertEqual(decoded.label_octal, "203")
        self.assertTrue(decoded.odd_parity_ok)
        self.assertTrue(decoded.finma_approved)
        self.assertEqual(decoded.verdict, "APPROVED_DETERMINISTIC")

    def test_arinc429_blocks_corrupted_parity(self) -> None:
        base = 0x83 | (1 << 8) | (0x1A2B << 10) | (3 << 29)
        bad_parity_bit = 0 if (bin(base).count("1") % 2 == 0) else 1
        raw_word = base | (bad_parity_bit << 31)

        decoded = self.decoder.decode_arinc429(raw_word)
        self.assertFalse(decoded.odd_parity_ok)
        self.assertFalse(decoded.finma_approved)
        self.assertEqual(decoded.verdict, "BLOCKED_PARITY_VIOLATION")


if __name__ == "__main__":
    unittest.main()
