#include "kaan_telemetry_digest.h"

#define FNV_OFFSET_BASIS 2166136261U
#define FNV_PRIME        16777619U

int kaan_digest_init(kaan_digest_state_t *st) {
    if (st == 0) { return -1; }
    st->sample_count = 0U;
    st->min_milli = 0xFFFFFFFFU;
    st->max_milli = 0U;
    st->sum_milli = 0U;
    st->rcs_pass_count = 0U;
    st->ew_pass_count = 0U;
    st->risk_pass_count = 0U;
    st->conf_pass_count = 0U;
    st->fnv1a_hash = FNV_OFFSET_BASIS;
    return 0;
}

int kaan_digest_push(kaan_digest_state_t *st, uint32_t value_milli) {
    uint32_t b;
    if (st == 0) { return -1; }
    if (value_milli < st->min_milli) { st->min_milli = value_milli; }
    if (value_milli > st->max_milli) { st->max_milli = value_milli; }
    st->sample_count += 1U;
    st->sum_milli += value_milli;
    if (value_milli <= KAAN_DIGEST_MAX_RCS_MILLI) { st->rcs_pass_count += 1U; }
    if (value_milli >= KAAN_DIGEST_MIN_LINK_MILLI) { st->ew_pass_count += 1U; }
    if (value_milli <= KAAN_DIGEST_MAX_RISK_MILLI) { st->risk_pass_count += 1U; }
    if (value_milli >= KAAN_DIGEST_MIN_CONF_MILLI) { st->conf_pass_count += 1U; }
    for (b = 0U; b < 4U; ++b) {
        uint32_t octet = (value_milli >> (b * 8U)) & 0xFFU;
        st->fnv1a_hash ^= octet;
        st->fnv1a_hash *= FNV_PRIME;
    }
    return 0;
}

uint32_t kaan_digest_mean_milli(const kaan_digest_state_t *st) {
    if ((st == 0) || (st->sample_count == 0U)) { return 0U; }
    return st->sum_milli / st->sample_count;
}
