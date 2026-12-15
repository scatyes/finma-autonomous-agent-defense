from dataclasses import dataclass

HAVSET_GATE_MAX_RISK_MILLI = 19
HAVSET_MIN_CONF_MILLI = 985
HAVSET_MAX_RCS_MILLI = 250

BAND_FACTORS = {
    0: 1000,  # X
    1: 1050,  # Ku
    2: 1180,  # S
    3: 1350,  # VHF
}

@dataclass(frozen=True)
class HavsetRcsInput:
    azimuth_mdeg: int
    elevation_mdeg: int
    base_rcs_milli: int
    iwb_delta_milli: int
    risk_milli: int
    conf_milli: int
    band: int = 0

@dataclass(frozen=True)
class HavsetRcsResult:
    effective_rcs_milli: int
    approved: bool
    reason_code: int

def eval_havset_rcs(inp: HavsetRcsInput) -> HavsetRcsResult:
    aspect_pen = (abs(inp.azimuth_mdeg) // 1500) * 12 + (abs(inp.elevation_mdeg) // 2000) * 8
    factor = BAND_FACTORS.get(inp.band, 2000)
    raw = inp.base_rcs_milli + inp.iwb_delta_milli + aspect_pen
    eff = (raw * factor) // 1000
    if inp.conf_milli < HAVSET_MIN_CONF_MILLI:
        return HavsetRcsResult(eff, False, 1)
    if inp.risk_milli > HAVSET_GATE_MAX_RISK_MILLI:
        return HavsetRcsResult(eff, False, 2)
    if eff > HAVSET_MAX_RCS_MILLI:
        return HavsetRcsResult(eff, False, 3)
    return HavsetRcsResult(eff, True, 0)
