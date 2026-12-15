#ifndef KAAN_HAVSET_FRESEC_H
#define KAAN_HAVSET_FRESEC_H

#include <stdint.h>

#define HAVSET_GATE_MAX_RISK_MILLI 19U
#define HAVSET_MIN_CONF_MILLI      985U
#define HAVSET_MAX_RCS_MILLI       250U

typedef enum {
    FRESEC_BAND_X   = 0,
    FRESEC_BAND_KU  = 1,
    FRESEC_BAND_S   = 2,
    FRESEC_BAND_VHF = 3
} fresec_band_t;

typedef struct {
    int32_t  azimuth_mdeg;
    int32_t  elevation_mdeg;
    uint32_t base_rcs_milli;
    uint32_t iwb_delta_milli;
    uint32_t risk_milli;
    uint32_t conf_milli;
    uint8_t  band;
} havset_rcs_input_t;

typedef struct {
    uint32_t effective_rcs_milli;
    uint8_t  approved;
    uint8_t  reason_code;
} havset_rcs_result_t;

int havset_eval_rcs(const havset_rcs_input_t *in, havset_rcs_result_t *out);

#endif
