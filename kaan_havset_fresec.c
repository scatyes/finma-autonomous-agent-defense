#include "kaan_havset_fresec.h"

static uint32_t abs_i32(int32_t v) {
    return (v < 0) ? (uint32_t)(-v) : (uint32_t)v;
}

static uint32_t band_factor_milli(uint8_t band) {
    if (band == (uint8_t)FRESEC_BAND_X)   { return 1000U; }
    if (band == (uint8_t)FRESEC_BAND_KU)  { return 1050U; }
    if (band == (uint8_t)FRESEC_BAND_S)   { return 1180U; }
    if (band == (uint8_t)FRESEC_BAND_VHF) { return 1350U; }
    return 2000U;
}

int havset_eval_rcs(const havset_rcs_input_t *in, havset_rcs_result_t *out) {
    uint32_t az;
    uint32_t el;
    uint32_t aspect_pen;
    uint32_t factor;
    uint32_t raw;
    if ((in == 0) || (out == 0)) { return -1; }
    out->approved = 0U;
    out->reason_code = 0U;
    az = abs_i32(in->azimuth_mdeg);
    el = abs_i32(in->elevation_mdeg);
    aspect_pen = (az / 1500U) * 12U + (el / 2000U) * 8U;
    factor = band_factor_milli(in->band);
    raw = in->base_rcs_milli + in->iwb_delta_milli + aspect_pen;
    out->effective_rcs_milli = (raw * factor) / 1000U;
    if (in->conf_milli < HAVSET_MIN_CONF_MILLI) {
        out->reason_code = 1U;
        return 0;
    }
    if (in->risk_milli > HAVSET_GATE_MAX_RISK_MILLI) {
        out->reason_code = 2U;
        return 0;
    }
    if (out->effective_rcs_milli > HAVSET_MAX_RCS_MILLI) {
        out->reason_code = 3U;
        return 0;
    }
    out->approved = 1U;
    return 0;
}
