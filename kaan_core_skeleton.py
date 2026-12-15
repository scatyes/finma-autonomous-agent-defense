from dataclasses import dataclass
from kaan_rcs_budget_bridge import (
    RcsBudgetSample,
    RcsBudgetVerdict,
    evaluate_havset_fresec_rcs,
)

CORE_MAX_RISK_MILLI = 19
CORE_MIN_CONF_MILLI = 985
CORE_MAX_SPOOF_MDEG = 1500
CORE_MAX_DOOR_MS = 1800
POISON_WORDS = {0xDEAD, 0xADDE}

@dataclass(frozen=True)
class CoreFrame:
    raw_bus_word: int
    parity_ok: bool
    confidence_milli: int
    risk_milli: int
    sensor_div_mdeg: int
    door_ms: int
    rcs: RcsBudgetSample

@dataclass(frozen=True)
class CoreDecision:
    approved: bool
    stage_mask: int
    status: str
    rcs_verdict: RcsBudgetVerdict | None = None

def kaan_core_step(frame: CoreFrame) -> CoreDecision:
    mask = 0
    if (not frame.parity_ok) or (frame.raw_bus_word in POISON_WORDS):
        return CoreDecision(False, mask, "CORE_REJECT_BUS")
    mask |= 0x01
    if frame.confidence_milli < CORE_MIN_CONF_MILLI:
        return CoreDecision(False, mask, "CORE_REJECT_CONFIDENCE")
    if frame.risk_milli > CORE_MAX_RISK_MILLI:
        return CoreDecision(False, mask, "CORE_REJECT_RISK")
    mask |= 0x02
    if frame.sensor_div_mdeg > CORE_MAX_SPOOF_MDEG:
        return CoreDecision(False, mask, "CORE_REJECT_SPOOF")
    mask |= 0x04
    if frame.door_ms > CORE_MAX_DOOR_MS:
        return CoreDecision(False, mask, "CORE_REJECT_IWB_DOOR")
    mask |= 0x08
    rcs_v = evaluate_havset_fresec_rcs(frame.rcs)
    if not rcs_v.approved:
        return CoreDecision(False, mask, "CORE_REJECT_RCS", rcs_v)
    mask |= 0x10
    return CoreDecision(True, mask, "CORE_OK", rcs_v)
