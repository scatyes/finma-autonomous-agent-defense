from dataclasses import dataclass

RCS_MAX_DELTA_MILLI = 250
RCS_MAX_RISK_MILLI = 19
RCS_MIN_CONF_MILLI = 985

BAND_NAMES = {0: "X", 1: "Ku", 2: "S", 3: "L"}

@dataclass(frozen=True)
class RcsBudgetSample:
    aspect_mdeg: int
    band: int
    base_rcs_milli: int
    bay_delta_milli: int
    emitter_leak_milli: int
    risk_milli: int
    confidence_milli: int
    emcon_active: bool = True

@dataclass(frozen=True)
class RcsBudgetVerdict:
    approved: bool
    total_delta_milli: int
    effective_budget_milli: int
    reason: str

def _band_cap(band: int, abs_mdeg: int) -> int:
    if band in (0, 1):
        return 200 if abs_mdeg <= 30000 else 250
    if band == 2:
        return 220 if abs_mdeg <= 30000 else 250
    return RCS_MAX_DELTA_MILLI

def evaluate_havset_fresec_rcs(sample: RcsBudgetSample) -> RcsBudgetVerdict:
    cap = _band_cap(sample.band, abs(sample.aspect_mdeg))
    leak = 0 if sample.emcon_active else sample.emitter_leak_milli
    total = sample.bay_delta_milli + leak
    if sample.confidence_milli < RCS_MIN_CONF_MILLI:
        return RcsBudgetVerdict(False, total, cap, "LOW_CONFIDENCE")
    if sample.risk_milli > RCS_MAX_RISK_MILLI:
        return RcsBudgetVerdict(False, total, cap, "RISK_GATE_EXCEEDED")
    if total > cap:
        return RcsBudgetVerdict(False, total, cap, "RCS_BUDGET_EXCEEDED")
    return RcsBudgetVerdict(True, total, cap, "OK")
