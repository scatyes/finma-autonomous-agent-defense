#ifndef KAAN_HEALTH_QUORUM_H
#define KAAN_HEALTH_QUORUM_H

#include <stdint.h>

#define KAAN_QUORUM_MIN_VOTE 2U
#define KAAN_QUORUM_MAX_RCS  250U
#define KAAN_QUORUM_MIN_EW   400U
#define KAAN_QUORUM_MIN_FUEL 15U

typedef struct {
    uint32_t rcs_milli;
    uint32_t ew_milli;
    uint32_t fuel_pct;
} kaan_quorum_input_t;

typedef struct {
    uint8_t votes;
    uint8_t quorum_met;
} kaan_quorum_result_t;

int kaan_eval_health_quorum(const kaan_quorum_input_t *in, kaan_quorum_result_t *out);

#endif
