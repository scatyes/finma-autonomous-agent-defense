/* Proprietary & Confidential - Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 * KAAN v5.3/v6 Core Skeleton <-> RTOS Core Unified Deterministic Gate (MISRA-C / 0-Heap)
 */
#include "kaan_rtos_unified.h"

unified_cycle_output_t kaan_rtos_unified_step(const unified_cycle_input_t *in) {
    unified_cycle_output_t out;
    core_decision_t core_dec;

    out.approved = false;
    out.stage_mask = 0x00U;
    out.core_status = CORE_REJECT_NULL;
    out.routed_partition = UNIFIED_PART_DAL_B_MISSION_CORE;
    out.action_code = 999U;

    if (in == 0) {
        return out;
    }

    /* 1. Katman: 5 Asamali Deterministik Core Skeleton Kapisi (BUS->FINMA->HMD->IWB->RCS) */
    core_dec = kaan_core_step(&in->core_frame);
    out.stage_mask = core_dec.stage_mask;
    out.core_status = core_dec.status;

    if (core_dec.approved == 0U) {
        out.approved = false;
        out.routed_partition = UNIFIED_PART_DAL_B_MISSION_CORE;
        out.action_code = 999U;
        return out;
    }

    /* 2. Katman: ARINC 653 DAL-A Yazma Korumasi & AST Imza Kilidi */
    if ((in->target_partition == UNIFIED_PART_DAL_A_FLIGHT_CTRL && in->write_request) ||
        (!in->ast_signature_clean)) {
        out.approved = false;
        out.routed_partition = UNIFIED_PART_DAL_B_MISSION_CORE;
        out.action_code = 999U;
        return out;
    }

    /* 3. Katman: Onayli Karar Yonlendirme */
    out.approved = true;
    if (in->flight_mode == UNIFIED_MODE_MANNED) {
        out.routed_partition = UNIFIED_PART_DAL_C_TACTICAL_ADV;
        out.action_code = 100U;
    } else {
        out.routed_partition = UNIFIED_PART_DAL_B_MISSION_CORE;
        out.action_code = in->datalink_lost ? 201U : 200U;
    }

    return out;
}