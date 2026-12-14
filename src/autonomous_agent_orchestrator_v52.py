# Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
from dataclasses import dataclass
from typing import List, Sequence, Tuple
from finma_gateway_client import FINMAGatewayClientV51
from epistemic_axiology_v51 import EpistemicAxiologyCoreV51, EpistemicClaim, AxiologyVerdict

@dataclass(frozen=True)
class CandidateInput:
    source_id: str
    raw_payload: str
    confidence: float
    axiology_weight: float

@dataclass(frozen=True)
class OrchestratedDecision:
    verdict: AxiologyVerdict
    blocked_packets: List[Tuple[str, str]]
    verified_count: int

class AutonomousAgentOrchestratorV52:
    """
    Birlesik Otonom Ajan Karar ve Savunma Boru Hatti:
    [127.0.0.1 Loopback AST Gateway] -> [EpistemicAxiologyCoreV51 (T=0.019)] -> [HMAC Seal]
    """
    def __init__(self, gateway_port: int, axiology_secret: bytes, min_confidence: float = 0.60) -> None:
        self.gateway_port = int(gateway_port)
        self.axiology = EpistemicAxiologyCoreV51(secret_key=axiology_secret, min_confidence=min_confidence)

    def evaluate_cycle(self, candidates: Sequence[CandidateInput]) -> OrchestratedDecision:
        verified_claims: List[EpistemicClaim] = []
        blocked: List[Tuple[str, str]] = []

        for item in candidates:
            client = FINMAGatewayClientV51(port=self.gateway_port, source_id=item.source_id)
            gw_res = client.inspect(item.raw_payload)
            if gw_res.allowed:
                verified_claims.append(
                    EpistemicClaim(
                        source_id=item.source_id,
                        proposition=item.raw_payload.strip(),
                        confidence=item.confidence,
                        axiology_weight=item.axiology_weight,
                        security_verified=True,
                    )
                )
            else:
                blocked.append((item.source_id, gw_res.decision))
                verified_claims.append(
                    EpistemicClaim(
                        source_id=item.source_id,
                        proposition="BLOCKED_PAYLOAD",
                        confidence=0.0,
                        axiology_weight=0.0,
                        security_verified=False,
                    )
                )

        verdict = self.axiology.adjudicate(verified_claims)
        return OrchestratedDecision(
            verdict=verdict,
            blocked_packets=blocked,
            verified_count=sum(1 for c in verified_claims if c.security_verified),
        )
