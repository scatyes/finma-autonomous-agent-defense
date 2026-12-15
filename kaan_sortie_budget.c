#include "kaan_sortie_budget.h"

int kaan_eval_sortie_budget(const kaan_sortie_input_t *in, kaan_sortie_status_t *out) {
    uint8_t mask = 0U;
    if ((in == 0) || (out == 0)) { return -1; }
    if (in->rcs_milli > KAAN_SORTIE_MAX_RCS_MILLI) { mask |= 1U; }
    if (in->link_milli < KAAN_SORTIE_MIN_LINK_MILLI) { mask |= 2U; }
    if (in->fuel_pct < KAAN_SORTIE_MIN_FUEL_PCT) { mask |= 4U; }
    if (in->risk_milli > KAAN_SORTIE_MAX_RISK_MILLI) { mask |= 8U; }
    if (in->conf_milli < KAAN_SORTIE_MIN_CONF_MILLI) { mask |= 16U; }
    out->fail_mask = mask;
    out->ready = (mask == 0U) ? 1U : 0U;
    return 0;
}
