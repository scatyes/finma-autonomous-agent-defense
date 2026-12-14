# Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
import hashlib, hmac, math
from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

@dataclass(frozen=True)
class EpistemicClaim:
    source_id: str
    proposition: str
    confidence: float
    axiology_weight: float
    security_verified: bool

@dataclass(frozen=True)
class AxiologyVerdict:
    selected_proposition: str
    winning_source: str
    determinism_score: float
    ai_temperature: float
    conflict_resolved: bool
    rejected_sources: List[str]
    decision_seal: str

class EpistemicAxiologyCoreV51:
    """
    Epistemik Aksiyoloji Karar ve Celiski Cozme Cekirdegi (ai_temperature = 0.019).
    Zero-dependency (stdlib_compliant=True), deterministik softmax ve HMAC-SHA256 muhurlu.
    """
    AI_TEMPERATURE: float = 0.019

    def __init__(self, secret_key: bytes, min_confidence: float = 0.60) -> None:
        if not secret_key or len(secret_key) < 16:
            raise ValueError("Karar muhur anahtari en az 16 bayt olmalidir.")
        self._secret_key = secret_key
        self.min_confidence = float(min_confidence)

    def _compute_utility(self, claim: EpistemicClaim) -> float:
        if not claim.security_verified or claim.confidence < self.min_confidence:
            return -1e9
        c = max(0.0, min(1.0, float(claim.confidence)))
        w = max(0.0, min(2.0, float(claim.axiology_weight)))
        return (c * 0.65) + ((w / 2.0) * 0.35)

    def _seal(self, prop: str, src: str, score: float) -> str:
        msg = f"{self.AI_TEMPERATURE:.3f}|{src}|{prop}|{score:.6f}".encode("utf-8")
        return hmac.new(self._secret_key, msg, hashlib.sha256).hexdigest()

    def adjudicate(self, claims: Sequence[EpistemicClaim]) -> AxiologyVerdict:
        if not claims:
            seal = self._seal("HOLD_SAFE_MODE", "NONE", 0.0)
            return AxiologyVerdict("HOLD_SAFE_MODE", "NONE", 0.0, self.AI_TEMPERATURE, False, [], seal)

        scored: List[Tuple[float, EpistemicClaim]] = [(self._compute_utility(c), c) for c in claims]
        valid = [(u, c) for u, c in scored if u > -1e8]
        rejected = [c.source_id for u, c in scored if u <= -1e8]

        if not valid:
            seal = self._seal("HOLD_SAFE_MODE_ALL_REJECTED", "NONE", 0.0)
            return AxiologyVerdict("HOLD_SAFE_MODE_ALL_REJECTED", "NONE", 0.0, self.AI_TEMPERATURE, len(claims) > 1, rejected, seal)

        max_u = max(u for u, _ in valid)
        exps = [math.exp((u - max_u) / self.AI_TEMPERATURE) for u, _ in valid]
        total_exp = sum(exps)
        probs = [e / total_exp for e in exps]

        best_idx = max(range(len(valid)), key=lambda i: (probs[i], valid[i][1].source_id))
        win_claim = valid[best_idx][1]
        win_prob = round(probs[best_idx], 6)
        distinct_props = {c.proposition.strip() for _, c in valid}
        for i, (_, c) in enumerate(valid):
            if i != best_idx:
                rejected.append(c.source_id)

        seal = self._seal(win_claim.proposition, win_claim.source_id, win_prob)
        return AxiologyVerdict(
            selected_proposition=win_claim.proposition,
            winning_source=win_claim.source_id,
            determinism_score=win_prob,
            ai_temperature=self.AI_TEMPERATURE,
            conflict_resolved=len(distinct_props) > 1,
            rejected_sources=rejected,
            decision_seal=seal,
        )
