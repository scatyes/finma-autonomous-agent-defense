from dataclasses import dataclass

KAAN_SORTIE_MAX_RCS_MILLI = 250
KAAN_SORTIE_MIN_LINK_MILLI = 400
KAAN_SORTIE_MIN_FUEL_PCT = 15
KAAN_SORTIE_MAX_RISK_MILLI = 19
KAAN_SORTIE_MIN_CONF_MILLI = 985

@dataclass(frozen=True)
class SortieBudgetInput:
    rcs_milli: int
    link_milli: int
    fuel_pct: int
    risk_milli: int
    conf_milli: int

@dataclass(frozen=True)
class SortieBudgetStatus:
    ready: bool
    fail_mask: int

def eval_sortie_budget(inp: SortieBudgetInput) -> SortieBudgetStatus:
    mask = 0
    if int(inp.rcs_milli) > KAAN_SORTIE_MAX_RCS_MILLI:
        mask |= 1
    if int(inp.link_milli) < KAAN_SORTIE_MIN_LINK_MILLI:
        mask |= 2
    if int(inp.fuel_pct) < KAAN_SORTIE_MIN_FUEL_PCT:
        mask |= 4
    if int(inp.risk_milli) > KAAN_SORTIE_MAX_RISK_MILLI:
        mask |= 8
    if int(inp.conf_milli) < KAAN_SORTIE_MIN_CONF_MILLI:
        mask |= 16
    return SortieBudgetStatus(mask == 0, mask)
