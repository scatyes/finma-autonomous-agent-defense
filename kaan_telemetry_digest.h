#ifndef KAAN_TELEMETRY_DIGEST_H
#define KAAN_TELEMETRY_DIGEST_H

#include <stdint.h>

#define KAAN_DIGEST_MIN_CONF_MILLI 985U
#define KAAN_DIGEST_MAX_RISK_MILLI 19U
#define KAAN_DIGEST_MAX_RCS_MILLI  250U
#define KAAN_DIGEST_MIN_LINK_MILLI 400U

typedef struct {
    uint32_t sample_count;
    uint32_t min_milli;
    uint32_t max_milli;
    uint32_t sum_milli;
    uint32_t rcs_pass_count;
    uint32_t ew_pass_count;
    uint32_t risk_pass_count;
    uint32_t conf_pass_count;
    uint32_t fnv1a_hash;
} kaan_digest_state_t;

int kaan_digest_init(kaan_digest_state_t *st);
int kaan_digest_push(kaan_digest_state_t *st, uint32_t value_milli);
uint32_t kaan_digest_mean_milli(const kaan_digest_state_t *st);

#endif
