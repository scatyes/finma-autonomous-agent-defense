#include "kaan_gate_matrix.h"

int kaan_eval_gate_matrix(
    const uint32_t *values_milli,
    uint32_t count,
    kaan_gate_matrix_summary_t *out
) {
    uint32_t i;
    if ((values_milli == 0) || (out == 0)) { return -1; }
    if (count > KAAN_MATRIX_MAX_ITEMS) { return -2; }
    out->total = count;
    out->rcs_ok = 0U;
    out->ew_ok = 0U;
    out->risk_ok = 0U;
    out->conf_ok = 0U;
    out->all_ok = 0U;
    for (i = 0U; i < count; ++i) {
        uint32_t v = values_milli[i];
        uint8_t r_ok = (v <= KAAN_MATRIX_MAX_RCS) ? 1U : 0U;
        uint8_t e_ok = (v >= KAAN_MATRIX_MIN_EW) ? 1U : 0U;
        uint8_t k_ok = (v <= KAAN_MATRIX_MAX_RISK) ? 1U : 0U;
        uint8_t c_ok = (v >= KAAN_MATRIX_MIN_CONF) ? 1U : 0U;
        out->rcs_ok += r_ok;
        out->ew_ok += e_ok;
        out->risk_ok += k_ok;
        out->conf_ok += c_ok;
        if ((r_ok & e_ok & k_ok & c_ok) != 0U) {
            out->all_ok += 1U;
        }
    }
    return 0;
}
