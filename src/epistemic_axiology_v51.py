#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FINMA Core v5.1 / Autonomous ADR Satellite v10.1
Epistemic Axiology Decision Core (epistemic_axiology_v51.py)
Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
Zero-dependency Python stdlib implementation.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import math
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

AI_TEMPERATURE_DETERMINISTIC: float = 0.019


class AxiologicalVerdict(str, Enum):
    EXECUTE = "EXECUTE"
    DEFER_TELEMETRY = "DEFER_TELEMETRY"
    QUARANTINE_CONFLICT = "QUARANTINE_CONFLICT"
    ABORT_CRITICAL = "ABORT_CRITICAL"


@dataclass(frozen=True)
class EpistemicClaim:
    source_id: str
    domain: str  # e.g., "ORBITAL_NAV", "PROPULSION", "AGENT_INTENT", "SECURITY_AST"
    proposition: str
    confidence: float  # 0.0 .. 1.0
    axiological_weight: float  # 0.0 .. 1.0 (Safety/Integrity priority)
    timestamp: float = field(default_factory=time.time)
    evidence_hash: str = ""

    def normalized_score(self, temperature: float = AI_TEMPERATURE_DETERMINISTIC) -> float:
        c = max(0.0, min(1.0, float(self.confidence)))
        w = max(0.0, min(1.0, float(self.axiological_weight)))
        t = max(1e-6, float(temperature))
        raw = (c * 0.55) + (w * 0.45)
        # Sharp deterministic sigmoid sharpening anchored at 0.5 around ultra-low temperature
        sharpened = 1.0 / (1.0 + math.exp(-((raw - 0.5) / max(t * 4.0, 0.05))))
        return round(sharpened, 6)


@dataclass(frozen=True)
class AxiologicalDecision:
    verdict: AxiologicalVerdict
    selected_proposition: Optional[str]
    dominant_source: Optional[str]
    certainty_index: float
    conflict_delta: float
    temperature: float
    rationale: str
    seal_hmac: str
    evaluated_count: int


class EpistemicAxiologyCoreV51:
    """
    Deterministic conflict resolver and axiological gatekeeper.
    Enforces safety-first axiology under ai_temperature = 0.019.
    """

    def __init__(
        self,
        signing_key: bytes = b"FINMA_V51_EPISTEMIC_AXIOLOGY_ROOT_KEY",
        temperature: float = AI_TEMPERATURE_DETERMINISTIC,
        min_execution_certainty: float = 0.78,
        max_tolerable_conflict: float = 0.22,
    ) -> None:
        self._signing_key = signing_key
        self.temperature = float(temperature)
        self.min_execution_certainty = float(min_execution_certainty)
        self.max_tolerable_conflict = float(max_tolerable_conflict)

    def _sign_decision(self, payload: Dict[str, Any]) -> str:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hmac.new(self._signing_key, canonical, hashlib.sha256).hexdigest()

    def evaluate(
        self,
        claims: List[EpistemicClaim],
        hard_safety_veto: bool = False,
    ) -> AxiologicalDecision:
        if hard_safety_veto:
            base = {
                "verdict": AxiologicalVerdict.ABORT_CRITICAL.value,
                "selected": None,
                "certainty": 0.0,
                "conflict_delta": 1.0,
                "temp": self.temperature,
                "count": len(claims),
            }
            return AxiologicalDecision(
                verdict=AxiologicalVerdict.ABORT_CRITICAL,
                selected_proposition=None,
                dominant_source="HARD_SAFETY_INTERLOCK",
                certainty_index=0.0,
                conflict_delta=1.0,
                temperature=self.temperature,
                rationale="Hard safety interlock triggered; axiological abort enforced.",
                seal_hmac=self._sign_decision(base),
                evaluated_count=len(claims),
            )

        if not claims:
            base = {
                "verdict": AxiologicalVerdict.DEFER_TELEMETRY.value,
                "selected": None,
                "certainty": 0.0,
                "conflict_delta": 0.0,
                "temp": self.temperature,
                "count": 0,
            }
            return AxiologicalDecision(
                verdict=AxiologicalVerdict.DEFER_TELEMETRY,
                selected_proposition=None,
                dominant_source=None,
                certainty_index=0.0,
                conflict_delta=0.0,
                temperature=self.temperature,
                rationale="No epistemic claims supplied; deferring execution until telemetry arrives.",
                seal_hmac=self._sign_decision(base),
                evaluated_count=0,
            )

        # Group by proposition to aggregate multi-source corroboration deterministically
        buckets: Dict[str, List[Tuple[EpistemicClaim, float]]] = {}
        for claim in claims:
            score = claim.normalized_score(self.temperature)
            buckets.setdefault(claim.proposition, []).append((claim, score))

        ranked: List[Tuple[str, float, str]] = []
        for prop, items in buckets.items():
            # Deterministic consensus aggregation: highest score + bounded multi-source corroboration boost
            items_sorted = sorted(items, key=lambda x: (-x[1], x[0].source_id))
            top_claim, top_score = items_sorted[0]
            corroboration = sum(s * 0.12 for _, s in items_sorted[1:])
            total_score = min(1.0, round(top_score + corroboration, 6))
            ranked.append((prop, total_score, top_claim.source_id))

        ranked.sort(key=lambda r: (-r[1], r[0]))
        best_prop, best_score, best_source = ranked[0]
        second_score = ranked[1][1] if len(ranked) > 1 else 0.0
        conflict_delta = round(second_score / best_score, 6) if (len(ranked) > 1 and best_score > 0) else 0.0

        if len(ranked) > 1 and conflict_delta > self.max_tolerable_conflict and best_score < 0.92:
            verdict = AxiologicalVerdict.QUARANTINE_CONFLICT
            rationale = (
                f"Epistemic contradiction detected (conflict_delta={conflict_delta:.4f} > "
                f"{self.max_tolerable_conflict:.4f}); isolating competing propositions."
            )
            selected = None
        elif best_score < self.min_execution_certainty:
            verdict = AxiologicalVerdict.DEFER_TELEMETRY
            rationale = (
                f"Deterministic certainty ({best_score:.4f}) below axiological threshold "
                f"({self.min_execution_certainty:.4f}); awaiting higher-fidelity confirmation."
            )
            selected = None
        else:
            verdict = AxiologicalVerdict.EXECUTE
            rationale = (
                f"Axiological consensus achieved at T={self.temperature} "
                f"(certainty={best_score:.4f}, conflict_delta={conflict_delta:.4f})."
            )
            selected = best_prop

        payload = {
            "verdict": verdict.value,
            "selected": selected,
            "certainty": best_score,
            "conflict_delta": conflict_delta,
            "temp": self.temperature,
            "count": len(claims),
        }
        return AxiologicalDecision(
            verdict=verdict,
            selected_proposition=selected,
            dominant_source=best_source,
            certainty_index=best_score,
            conflict_delta=conflict_delta,
            temperature=self.temperature,
            rationale=rationale,
            seal_hmac=self._sign_decision(payload),
            evaluated_count=len(claims),
        )


if __name__ == "__main__":
    core = EpistemicAxiologyCoreV51()
    sample_claims = [
        EpistemicClaim("STAR_TRACKER_A", "ORBITAL_NAV", "HOLD_ATTITUDE_NADIR", 0.96, 0.95),
        EpistemicClaim("IMU_GYRO_B", "ORBITAL_NAV", "HOLD_ATTITUDE_NADIR", 0.91, 0.90),
        EpistemicClaim("UNTRUSTED_SUB_AGENT", "AGENT_INTENT", "SLEW_OFF_AXIS", 0.35, 0.15),
    ]
    res = core.evaluate(sample_claims)
    print(json.dumps({
        "verdict": res.verdict.value,
        "selected": res.selected_proposition,
        "certainty": res.certainty_index,
        "conflict_delta": res.conflict_delta,
        "temperature": res.temperature,
        "seal": res.seal_hmac[:16] + "..."
    }, indent=2))