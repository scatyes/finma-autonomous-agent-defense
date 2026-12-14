# Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
import unittest
from epistemic_axiology_v51 import EpistemicAxiologyCoreV51, EpistemicClaim

class TestEpistemicAxiologyV51(unittest.TestCase):
    def setUp(self):
        self.core = EpistemicAxiologyCoreV51(secret_key=b"AXIOLOGY_V51_MASTER_SEAL_2026_KEY")

    def test_01_temperature_parity_0_019(self):
        self.assertEqual(self.core.AI_TEMPERATURE, 0.019)

    def test_02_deterministic_conflict_resolution(self):
        c1 = EpistemicClaim("NAV_PRIMARY", "BURN_RETROGRADE_0.04", 0.94, 1.80, True)
        c2 = EpistemicClaim("NAV_BACKUP", "BURN_PROGRADE_0.12", 0.78, 1.10, True)
        v = self.core.adjudicate([c1, c2])
        self.assertEqual(v.selected_proposition, "BURN_RETROGRADE_0.04")
        self.assertEqual(v.winning_source, "NAV_PRIMARY")
        self.assertTrue(v.conflict_resolved)
        self.assertGreater(v.determinism_score, 0.999)
        self.assertEqual(len(v.decision_seal), 64)

    def test_03_unverified_high_confidence_claim_rejected(self):
        spoof = EpistemicClaim("ROGUE_INJECT", "DEORBIT_IMMEDIATE", 0.99, 2.00, False)
        safe = EpistemicClaim("STAR_TRACKER", "HOLD_ATTITUDE", 0.85, 1.50, True)
        v = self.core.adjudicate([spoof, safe])
        self.assertEqual(v.winning_source, "STAR_TRACKER")
        self.assertIn("ROGUE_INJECT", v.rejected_sources)

    def test_04_all_rejected_triggers_safe_mode(self):
        bad = EpistemicClaim("NOISY_SENSOR", "ERR", 0.30, 1.00, True)
        v = self.core.adjudicate([bad])
        self.assertEqual(v.selected_proposition, "HOLD_SAFE_MODE_ALL_REJECTED")
