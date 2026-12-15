#include "kaan_threshold_audit.h"

int kaan_audit_eval_value(uint32_t value_milli, kaan_audit_flags_t *out) {
    if (out == 0) { return -1; }
    out->rcs_ok = (value_milli <= KAAN_AUDIT_MAX_RCS_MILLI) ? 1U : 0U;
    out->ew_ok = (value_milli >= KAAN_AUDIT_MIN_LINK_MILLI) ? 1U : 0U;
    out->risk_ok = (value_milli <= KAAN_AUDIT_MAX_RISK_MILLI) ? 1U : 0U;
    out->conf_ok = (value_milli >= KAAN_AUDIT_MIN_CONF_MILLI) ? 1U : 0U;
    out->rcs_headroom_milli = (value_milli <= KAAN_AUDIT_MAX_RCS_MILLI)
        ? (KAAN_AUDIT_MAX_RCS_MILLI - value_milli)
        : 0U;
    out->ew_gap_milli = (value_milli < KAAN_AUDIT_MIN_LINK_MILLI)
        ? (KAAN_AUDIT_MIN_LINK_MILLI - value_milli)
        : 0U;
    return 0;
}
