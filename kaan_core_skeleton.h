#ifndef KAAN_CORE_SKELETON_H
#define KAAN_CORE_SKELETON_H
#include <stdint.h>
#include "kaan_rcs_budget.h"

#define CORE_MAX_RISK_MILLI 19U
#define CORE_MIN_CONF_MILLI 985U
#define CORE_MAX_SPOOF_MDEG 1500U
#define CORE_MAX_DOOR_MS 1800U

typedef enum {
    CORE_OK = 0,
    CORE_REJECT_NULL = 1,
    CORE_REJECT_BUS = 2,
    CORE_REJECT_CONFIDENCE = 3,
    CORE_REJECT_RISK = 4,
    CORE_REJECT_SPOOF = 5,
    CORE_REJECT_IWB_DOOR = 6,
    CORE_REJECT_RCS = 7
} core_status_t;

typedef struct {
    uint16_t raw_bus_word;
    uint8_t parity_ok;
    uint16_t confidence_milli;
    uint16_t risk_milli;
    uint16_t sensor_div_mdeg;
    uint16_t door_ms;
    rcs_budget_sample_t rcs;
} core_frame_t;

typedef struct {
    uint8_t approved;
    uint8_t stage_mask;
    core_status_t status;
    rcs_budget_verdict_t rcs_verdict;
} core_decision_t;

core_decision_t kaan_core_step(const core_frame_t *frame);
#endif
