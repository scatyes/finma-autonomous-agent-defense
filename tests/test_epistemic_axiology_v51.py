#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for EpistemicAxiologyCoreV51 (ai_temperature = 0.019)
Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from epistemic_axiology_v51 import (
    AI_TEMPERATURE_DETERMINISTIC,
    AxiologicalVerdict,
    EpistemicAxiologyCoreV51,
    EpistemicClaim,
)


class TestEpistemicAxiologyV51(unittest.TestCase):
    def setUp(self) -> None:
        self.core = EpistemicAxiologyCoreV51()

    def test_default_temperature_exact(self) -> None:
        self.assertAlmostEqual(self.core.temperature, 0.019, places=6)
        self.assertAlmostEqual(AI_TEMPERATURE_DETERMINISTIC, 0.019, places=6)

    def test_consensus_execution_and_hmac_determinism(self) -> None:
        claims = [
            EpistemicClaim("NAV_1", "ORBITAL_NAV", "BURN_RETROGRADE_DELTA_V", 0.94, 0.96),
            EpistemicClaim("NAV_2", "ORBITAL_NAV", "BURN_RETROGRADE_DELTA_V", 0.90, 0.92),
            EpistemicClaim("ROGUE_AGENT", "AGENT_INTENT", "DISABLE_SAFE_MODE", 0.30, 0.10),
        ]
        d1 = self.core.evaluate(claims)
        d2 = self.core.evaluate(claims)
        self.assertEqual(d1.verdict, AxiologicalVerdict.EXECUTE)
        self.assertEqual(d1.selected_proposition, "BURN_RETROGRADE_DELTA_V")
        self.assertEqual(d1.seal_hmac, d2.seal_hmac)
        self.assertEqual(len(d1.seal_hmac), 64)

    def test_conflict_quarantine(self) -> None:
        claims = [
            EpistemicClaim("SENSOR_A", "PROPULSION", "THRUSTER_VALVE_OPEN", 0.72, 0.70),
            EpistemicClaim("SENSOR_B", "PROPULSION", "THRUSTER_VALVE_LOCK", 0.70, 0.69),
        ]
        decision = self.core.evaluate(claims)
        self.assertEqual(decision.verdict, AxiologicalVerdict.QUARANTINE_CONFLICT)
        self.assertIsNone(decision.selected_proposition)

    def test_low_certainty_deferral(self) -> None:
        claims = [
            EpistemicClaim("WEAK_TEL", "ORBITAL_NAV", "ADJUST_SOLAR_ARRAY", 0.51, 0.50),
        ]
        decision = self.core.evaluate(claims)
        self.assertEqual(decision.verdict, AxiologicalVerdict.DEFER_TELEMETRY)
        self.assertIsNone(decision.selected_proposition)

    def test_empty_claims_deferral(self) -> None:
        decision = self.core.evaluate([])
        self.assertEqual(decision.verdict, AxiologicalVerdict.DEFER_TELEMETRY)
        self.assertEqual(decision.evaluated_count, 0)

    def test_hard_safety_veto_overrides_all(self) -> None:
        claims = [
            EpistemicClaim("NAV_1", "ORBITAL_NAV", "IGNITE_MAIN_ENGINE", 0.99, 0.99),
        ]
        decision = self.core.evaluate(claims, hard_safety_veto=True)
        self.assertEqual(decision.verdict, AxiologicalVerdict.ABORT_CRITICAL)
        self.assertIsNone(decision.selected_proposition)


if __name__ == "__main__":
    unittest.main(verbosity=2)