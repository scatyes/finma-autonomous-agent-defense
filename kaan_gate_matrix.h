#ifndef KAAN_GATE_MATRIX_H
#define KAAN_GATE_MATRIX_H

#include <stdint.h>

#define KAAN_MATRIX_MAX_ITEMS 64U
#define KAAN_MATRIX_MAX_RCS   250U
#define KAAN_MATRIX_MIN_EW    400U
#define KAAN_MATRIX_MAX_RISK  19U
#define KAAN_MATRIX_MIN_CONF  985U

typedef struct {
    uint32_t total;
    uint32_t rcs_ok;
    uint32_t ew_ok;
    uint32_t risk_ok;
    uint32_t conf_ok;
    uint32_t all_ok;
} kaan_gate_matrix_summary_t;

int kaan_eval_gate_matrix(
    const uint32_t *values_milli,
    uint32_t count,
    kaan_gate_matrix_summary_t *out
);

#endif
