#include "kaan_rcs_budget.h"

static uint16_t band_budget_milli(rcs_freq_band_t band, int32_t abs_mdeg) {
    uint16_t cap = KAAN_RCS_MAX_DELTA_MILLI;
    if (band == RCS_BAND_X || band == RCS_BAND_KU) {
        cap = (abs_mdeg <= 30000) ? 200U : 250U;
    } else if (band == RCS_BAND_S) {
        cap = (abs_mdeg <= 30000) ? 220U : 250U;
    }
    return cap;
}

rcs_budget_verdict_t eval_havset_fresec_rcs(const rcs_budget_sample_t *s) {
    rcs_budget_verdict_t v = {0U, 0U, 0U, 1U};
    int32_t abs_mdeg = 0;
    uint32_t delta = 0U;
    if (s == 0) {
        return v;
    }
    abs_mdeg = (s->aspect_mdeg < 0) ? -s->aspect_mdeg : s->aspect_mdeg;
    v.effective_budget_milli = band_budget_milli(s->band, abs_mdeg);
    delta = (uint32_t)s->bay_delta_milli;
    if (s->emcon_active == 0U) {
        delta += (uint32_t)s->emitter_leak_milli;
    }
    v.total_delta_milli = (delta > 65535U) ? 65535U : (uint16_t)delta;
    if (s->confidence_milli < KAAN_RCS_MIN_CONF_MILLI) {
        v.reason_code = 2U;
        return v;
    }
    if (s->risk_milli > KAAN_RCS_MAX_RISK_MILLI) {
        v.reason_code = 3U;
        return v;
    }
    if (v.total_delta_milli > v.effective_budget_milli) {
        v.reason_code = 4U;
        return v;
    }
    v.approved = 1U;
    v.reason_code = 0U;
    return v;
}
