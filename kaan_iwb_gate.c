#include "kaan_iwb_gate.h"
int evaluate_iwb_release(
    const kaan_iwb_cmd_t *c,
    kaan_iwb_decision_t *o
) {
    if (!c || !o) return IWB_ERR_NULL;
    o->open_door = false;
    o->release_weapon = false;
    o->bay_id = c->bay_id;
    o->weapon = c->weapon;
    o->door_open_ms = 0U;
    o->finma_approved = false;
    if (!c->loaded) {
        o->status_code = IWB_ERR_EMPTY;
        return IWB_ERR_EMPTY;
    }
    if (!c->target_locked) {
        o->status_code = IWB_ERR_NO_LOCK;
        return IWB_ERR_NO_LOCK;
    }
    if (c->trust_milli < IWB_MIN_TRUST_MILLI ||
        c->risk_milli > IWB_TAU_RISK_MILLI) {
        o->status_code = IWB_ERR_RISK_GATE;
        return IWB_ERR_RISK_GATE;
    }
    if (!c->door_open_ms ||
        c->door_open_ms > IWB_MAX_DOOR_OPEN_MS ||
        c->rcs_delta_milli > IWB_MAX_RCS_DELTA_MILLI) {
        o->status_code = IWB_ERR_RCS_BUDGET;
        return IWB_ERR_RCS_BUDGET;
    }
    o->open_door = true;
    o->release_weapon = true;
    o->door_open_ms = c->door_open_ms;
    o->finma_approved = true;
    o->status_code = IWB_OK;
    return IWB_OK;
}