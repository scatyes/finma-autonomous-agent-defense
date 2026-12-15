#ifndef KAAN_SORTIE_BUDGET_H
#define KAAN_SORTIE_BUDGET_H

#include <stdint.h>

#define KAAN_SORTIE_MAX_RCS_MILLI  250U
#define KAAN_SORTIE_MIN_LINK_MILLI 400U
#define KAAN_SORTIE_MIN_FUEL_PCT   15U
#define KAAN_SORTIE_MAX_RISK_MILLI 19U
#define KAAN_SORTIE_MIN_CONF_MILLI 985U

typedef struct {
    uint32_t rcs_milli;
    uint32_t link_milli;
    uint32_t fuel_pct;
    uint32_t risk_milli;
    uint32_t conf_milli;
} kaan_sortie_input_t;

typedef struct {
    uint8_t ready;
    uint8_t fail_mask;
} kaan_sortie_status_t;

int kaan_eval_sortie_budget(const kaan_sortie_input_t *in, kaan_sortie_status_t *out);

#endif
