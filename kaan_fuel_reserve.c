#include "kaan_fuel_reserve.h"

int kaan_eval_fuel_reserve(uint32_t fuel_pct, kaan_fuel_status_t *out) {
    if (out == 0) { return -1; }
    out->fuel_pct = fuel_pct;
    out->mission_ok = (fuel_pct >= KAAN_FUEL_MIN_PCT) ? 1U : 0U;
    out->rtb_advisory = (fuel_pct < KAAN_FUEL_RTB_PCT) ? 1U : 0U;
    out->reserve_margin_pct = (fuel_pct >= KAAN_FUEL_MIN_PCT)
        ? (fuel_pct - KAAN_FUEL_MIN_PCT)
        : 0U;
    return 0;
}
