#ifndef KAAN_THRESHOLD_AUDIT_H
#define KAAN_THRESHOLD_AUDIT_H

#include <stdint.h>

#define KAAN_AUDIT_MAX_RCS_MILLI  250U
#define KAAN_AUDIT_MIN_LINK_MILLI 400U
#define KAAN_AUDIT_MAX_RISK_MILLI 19U
#define KAAN_AUDIT_MIN_CONF_MILLI 985U

typedef struct {
    uint8_t rcs_ok;
    uint8_t ew_ok;
    uint8_t risk_ok;
    uint8_t conf_ok;
    uint32_t rcs_headroom_milli;
    uint32_t ew_gap_milli;
} kaan_audit_flags_t;

int kaan_audit_eval_value(uint32_t value_milli, kaan_audit_flags_t *out);

#endif
