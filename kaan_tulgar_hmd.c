#include "kaan_tulgar_hmd.h"
static int32_t hmd_abs(int32_t v) { return (v < 0) ? -v : v; }
int filter_tulgar_cue(const tulgar_track_t *t, tulgar_cue_t *o) {
    if (!t || !o) return HMD_ERR_NULL;
    o->track_id = t->track_id;
    o->symbology = SYM_SUPPRESSED;
    o->priority = 0U;
    o->finma_verified = false;
    if (hmd_abs(t->rel_az_mdeg) > HMD_FOV_HALF_MDEG ||
        hmd_abs(t->rel_el_mdeg) > HMD_FOV_HALF_MDEG) {
        o->status_code = HMD_ERR_OUT_OF_FOV;
        return HMD_ERR_OUT_OF_FOV;
    }
    if (t->trust_milli < HMD_MIN_TRUST_MILLI ||
        t->risk_milli > HMD_TAU_RISK_MILLI) {
        o->symbology = SYM_SPOOF_ALERT;
        o->priority = 9U;
        o->status_code = HMD_OK;
        return HMD_OK;
    }
    o->finma_verified = true;
    o->symbology = t->hostile ? SYM_VERIFIED_THREAT : SYM_FRIENDLY;
    o->priority = t->hostile ? (uint8_t)(5U + t->threat_level) : 2U;
    o->status_code = HMD_OK;
    return HMD_OK;
}
