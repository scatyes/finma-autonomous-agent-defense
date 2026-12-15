#ifndef KAAN_RCS_BUDGET_H
#define KAAN_RCS_BUDGET_H
#include <stdint.h>

#define KAAN_RCS_MAX_DELTA_MILLI 250U
#define KAAN_RCS_MAX_RISK_MILLI 19U
#define KAAN_RCS_MIN_CONF_MILLI 985U

typedef enum {
    RCS_BAND_X = 0,
    RCS_BAND_KU = 1,
    RCS_BAND_S = 2,
    RCS_BAND_L = 3
} rcs_freq_band_t;

typedef struct {
    int32_t aspect_mdeg;
    rcs_freq_band_t band;
    uint16_t base_rcs_milli;
    uint16_t bay_delta_milli;
    uint16_t emitter_leak_milli;
    uint16_t risk_milli;
    uint16_t confidence_milli;
    uint8_t emcon_active;
} rcs_budget_sample_t;

typedef struct {
    uint8_t approved;
    uint16_t total_delta_milli;
    uint16_t effective_budget_milli;
    uint8_t reason_code;
} rcs_budget_verdict_t;

rcs_budget_verdict_t eval_havset_fresec_rcs(const rcs_budget_sample_t *s);
#endif
