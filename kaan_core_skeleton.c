#include "kaan_core_skeleton.h"

core_decision_t kaan_core_step(const core_frame_t *f) {
    core_decision_t out = {0U, 0U, CORE_REJECT_NULL, {0U, 0U, 0U, 1U}};
    if (f == 0) {
        return out;
    }
    if (f->parity_ok == 0U || f->raw_bus_word == 0xDEADU || f->raw_bus_word == 0xADDEU) {
        out.status = CORE_REJECT_BUS;
        return out;
    }
    out.stage_mask |= 0x01U;
    if (f->confidence_milli < CORE_MIN_CONF_MILLI) {
        out.status = CORE_REJECT_CONFIDENCE;
        return out;
    }
    if (f->risk_milli > CORE_MAX_RISK_MILLI) {
        out.status = CORE_REJECT_RISK;
        return out;
    }
    out.stage_mask |= 0x02U;
    if (f->sensor_div_mdeg > CORE_MAX_SPOOF_MDEG) {
        out.status = CORE_REJECT_SPOOF;
        return out;
    }
    out.stage_mask |= 0x04U;
    if (f->door_ms > CORE_MAX_DOOR_MS) {
        out.status = CORE_REJECT_IWB_DOOR;
        return out;
    }
    out.stage_mask |= 0x08U;
    out.rcs_verdict = eval_havset_fresec_rcs(&f->rcs);
    if (out.rcs_verdict.approved == 0U) {
        out.status = CORE_REJECT_RCS;
        return out;
    }
    out.stage_mask |= 0x10U;
    out.approved = 1U;
    out.status = CORE_OK;
    return out;
}
