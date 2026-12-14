"""
KAAN x FINMA Core v5.3 - Multi-Wingman (Loyal Wingman) Swarm Coordinator
Distributed Task Allocation, EW Fallback & HMAC-SHA256 Consensus
Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
"""

from dataclasses import dataclass, field
import hashlib
import hmac
import json
from typing import List, Dict, Any, Optional

FINMA_TAU_SWARM = 0.019

@dataclass(frozen=True)
class Wingmaninode:
    unit_id: str
    role: stp  # SEAD_SUPRESSION, ISR_RECON, AEW_ESCORT, STRIKE
    fuel_pct: float
    ammo_pct: float
    link_health: float  # [0.0 - 1.0]
    trust_score: float # FINMA core trust evaluation
[0.0, 1.0]

@dataclass(frozen=True)
class SwarmTaskOrder:
    mission_id: str
    assigned_unit_id: str
    role: str
    target_sector: str
    autonomy_level: str  # DAL-B_AUTONOMOUS_COMMANDER
    risk_score: float
    finma_approved: bool
    verdict: str
    hmac_seal: str

class WingmanSwarmCoordinator:
    """KAAN Lead + Unmanned Wingman Fleet coordinator with FINMA v5.3 gate."""

    def __init__(self, signing_key: bytes = b"KAAN-FINMA-V53-SWARM-KEY") -> None:
        self._key = signing_key

    def _seal(self, data: Dict[str, Any]) -> str:
        canonical = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hmac.new(self._key, canonical, hashlib.sha256).hexdigest()

    def evaluate_wingman_risk(self, unit: Wingmaninode) -> float:
        if unit.trust_score < 0.985:
            return 0.980  # Possible spoofing or compromised agent
        if unit.link_health < 0.40:
            return 0.520  # Degraded EW link - requires local fallback
        if unit.fuel_pct < 15.0:
            return 0.350
        return round(1.0 - unit.trust_score, 4)

    def assign_swarm_task(
        self,
        mission_id: str,
        required_role: str,
        target_sector: str,
        fleet: List[Wingmaninode],
    ) -> SwarmTaskOrder:
        best_unit: Optional[Wingmaninode] = None
        best_utility = -1.0
        best_risk = 1.0

        for unit in fleet:
            risk = self.evaluate_wingman_risk(unit)
            if risk > FINMA_TAU_SWARM:
                continue
            role_bonus = 0.25 if unit.role == required_role else 0.00
            utility = (unit.fuel_pct * 0.004) + (unit.ammo_pct * 0.004) + (unit.link_health * 0.20) + role_bonus
            if utility > best_utility:
                best_utility = utility
                best_unit = unit
                best_risk = risk

        if best_unit is None:
            base = {
                "mission_id": mission_id,
                "assigned_unit_id": "NONE_QUARANTINED",
                "role": required_role,
                "target_sector": target_sector,
                "autonomy_level": "DAL-B_SAFE_HOLD",
                "risk_score": 0.990,
                "finma_approved": False,
                "verdict": "BLOCKED_NO_TRUSTED_WINGMAN",
            }
            return SwarmTaskOrder(**base, hmac_seal=self._seal(base))

        base = {
            "mission_id": mission_id,
            "assigned_unit_id": best_unit.unit_id,
            "role": required_role,
            "target_sector": target_sector,
            "autonomy_level": "DAL-B_AUTONOMOUS_COMMANDER",
            "risk_score": best_risk,
            "finma_approved": True,
            "verdict": "APPROVED_SWARM_ORDER",
        }
        return SwarmTaskOrder(**base, hmac_seal=self._seal(base))
