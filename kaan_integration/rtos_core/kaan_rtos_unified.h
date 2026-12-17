/* Proprietary & Confidential - Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 * KAAN v5.3/v6 Core Skeleton <-> RTOS Core Unified Deterministic Gate (MISRA-C / 0-Heap)
 */
#ifndef KAAN_RTOS_UNIFIED_H
#define KAAN_RTOS_UNIFIED_H

#include <stdint.h>
#include <stdbool.h>
#include "../../kaan_core_skeleton.h"

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    UNIFIED_MODE_MANNED = 0,
    UNIFIED_MODE_UNMANNED_6TH_GEN = 1
} unified_flight_mode_t;

typedef enum {
    UNIFIED_PART_DAL_A_FLIGHT_CTRL = 0,
    UNIFIED_PART_DAL_B_MISSION_CORE = 1,
    UNIFIED_PART_DAL_C_TACTICAL_ADV = 2
} unified_partition_t;

typedef struct {
    core_frame_t core_frame;
    unified_flight_mode_t flight_mode;
    unified_partition_t target_partition;
    bool write_request;
    bool datalink_lost;
    bool ast_signature_clean;
} unified_cycle_input_t;

typedef struct {
    bool approved;
    uint8_t stage_mask;
    core_status_t core_status;
    unified_partition_t routed_partition;
    uint16_t action_code; /* 100: Kask Oneri, 200: Otonom Icra, 201: LinkLoss RTB, 999: Karantina */
} unified_cycle_output_t;

unified_cycle_output_t kaan_rtos_unified_step(const unified_cycle_input_t *in);

#ifdef __cplusplus
}
#endif

#endif /* KAAN_RTOS_UNIFIED_H */