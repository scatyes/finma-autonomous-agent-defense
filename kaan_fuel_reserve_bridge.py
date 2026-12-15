from dataclasses import dataclass

KAAN_FUEL_MIN_PCT = 15
KAAN_FUEL_RTB_PCT = 25

@dataclass(frozen=True)
class FuelReserveStatus:
    fuel_pct: int
    mission_ok: bool
    rtb_advisory: bool
    reserve_margin_pct: int

def eval_fuel_reserve(fuel_pct: int) -> FuelReserveStatus:
    pct = max(0, min(100, int(fuel_pct)))
    mission_ok = pct >= KAAN_FUEL_MIN_PCT
    rtb_advisory = pct < KAAN_FUEL_RTB_PCT
    margin = (pct - KAAN_FUEL_MIN_PCT) if mission_ok else 0
    return FuelReserveStatus(pct, mission_ok, rtb_advisory, margin)
