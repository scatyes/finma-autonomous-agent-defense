#include "kaan_sensor_fusion.h"

static int32_t abs_i32(int32_t v) {
    return (v < 0) ? -v : v;
}

int fuse_kaan_sensors(
    bool emcon_silent,
    const kaan_sensor_obs_t *murad,
    const kaan_sensor_obs_t *karat,
    const kaan_sensor_obs_t *toygun,
    kaan_fused_track_t *out_track
) {
    int64_t sum_az = 0;
    int64_t sum_el = 0;
    uint32_t sum_w = 0U;
    uint8_t count = 0U;
    bool use_murad = (!emcon_silent) && (murad != 0) && murad->valid;
    bool use_karat = (karat != 0) && karat->valid;
    bool use_toygun = (toygun != 0) && toygun->valid;

    if (out_track == 0) {
        return FUSION_ERR_NULL;
    }

    out_track->fused_az_mdeg = 0;
    out_track->fused_el_mdeg = 0;
    out_track->trust_milli = 0U;
    out_track->risk_milli = 990U;
    out_track->active_sources = 0U;
    out_track->passive_only = emcon_silent || (!use_murad);
    out_track->finma_approved = false;
    out_track->status_code = FUSION_ERR_NO_TRACK;

    if (use_murad) {
        sum_az += (int64_t)murad->az_mdeg * (int64_t)murad->conf_milli;
        sum_el += (int64_t)murad->el_mdeg * (int64_t)murad->conf_milli;
        sum_w += murad->conf_milli;
        count++;
    }
    if (use_karat) {
        sum_az += (int64_t)karat->az_mdeg * (int64_t)karat->conf_milli;
        sum_el += (int64_t)karat->el_mdeg * (int64_t)karat->conf_milli;
        sum_w += karat->conf_milli;
        count++;
    }
    if (use_toygun) {
        sum_az += (int64_t)toygun->az_mdeg * (int64_t)toygun->conf_milli;
        sum_el += (int64_t)toygun->el_mdeg * (int64_t)toygun->conf_milli;
        sum_w += toygun->conf_milli;
        count++;
    }

    if ((count == 0U) || (sum_w == 0U)) {
        return FUSION_ERR_NO_TRACK;
    }

    if (use_murad && use_karat) {
        int32_t diff = abs_i32(murad->az_mdeg - karat->az_mdeg);
        if (diff > 1500) {
            out_track->risk_milli = 820U;
            out_track->trust_milli = 180U;
            out_track->active_sources = count;
            out_track->status_code = FUSION_ERR_SPOOF_RISK;
            return FUSION_ERR_SPOOF_RISK;
        }
    }

    out_track->fused_az_mdeg = (int32_t)(sum_az / (int64_t)sum_w);
    out_track->fused_el_mdeg = (int32_t)(sum_el / (int64_t)sum_w);
    out_track->active_sources = count;
    out_track->trust_milli = (uint16_t)(sum_w / (uint32_t)count);
    out_track->risk_milli = (uint16_t)(1000U - out_track->trust_milli);
    out_track->finma_approved = (out_track->risk_milli <= FUSION_TAU_RISK_MILLI);
    out_track->status_code = out_track->finma_approved ? FUSION_OK : FUSION_ERR_SPOOF_RISK;
    return out_track->status_code;
}