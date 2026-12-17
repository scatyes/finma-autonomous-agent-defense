/* Proprietary & Confidential - Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 * End-to-End RTOS Mission Loop: MIL-STD-1553B -> Unified Core Gate -> Wingman Swarm
 */
#include "kaan_rtos_mission_loop.h"

mission_cycle_result_t kaan_rtos_execute_mission_cycle(
    const uint16_t *bus_words,
    size_t bus_word_count,
    const unified_cycle_input_t *base_core_in,
    wingman_role_t required_role,
    const rtos_wingman_node_t *fleet,
    size_t fleet_count
) {
    mission_cycle_result_t res;
    mil1553_frame_t frame;
    unified_cycle_input_t core_in;
    uint8_t idx;
    int swarm_rc;

    res.status = MISSION_REJECT_NULL;
    res.approved = false;
    res.bus_rc = BUS_ERR_NULL_PTR;
    res.core_out.approved = false;
    res.core_out.stage_mask = 0x00U;
    res.core_out.core_status = CORE_REJECT_NULL;
    res.core_out.routed_partition = UNIFIED_PART_DAL_B_MISSION_CORE;
    res.core_out.action_code = 999U;
    res.swarm_order.assigned_unit_id = 0U;
    res.swarm_order.risk_milli = 1000U;
    res.swarm_order.utility_score = 0U;
    res.swarm_order.finma_approved = false;
    res.swarm_order.status_code = SWARM_ERR_NULL_PTR;

    if (bus_words == NULL || base_core_in == NULL || fleet == NULL) {
        return res;
    }

    /* 1. Katman: MIL-STD-1553B Veri Yolu Cozumleme & Enjeksiyon Korumasi */
    res.bus_rc = decode_mil1553_packet(bus_words, bus_word_count, &frame);
    if (res.bus_rc != BUS_OK || !frame.finma_approved) {
        res.status = MISSION_REJECT_BUS;
        return res;
    }

    /* 2. Katman: 5 Asamali Deterministik Core Kapisi + ARINC 653 DAL-A Korumasi */
    core_in = *base_core_in;
    core_in.core_frame.parity_ok = 1U;
    if (frame.risk_milli > core_in.core_frame.risk_milli) {
        core_in.core_frame.risk_milli = frame.risk_milli;
    }
    if (frame.word_count > 0U) {
        core_in.core_frame.raw_bus_word = frame.data_words[0];
        for (idx = 0U; idx < frame.word_count && idx < MIL1553_MAX_DATA_WORDS; idx++) {
            if (frame.data_words[idx] == 0xDEADU || frame.data_words[idx] == 0x0000U) {
                core_in.core_frame.raw_bus_word = frame.data_words[idx];
                break;
            }
        }
    }

    res.core_out = kaan_rtos_unified_step(&core_in);
    if (!res.core_out.approved) {
        res.status = MISSION_REJECT_CORE;
        return res;
    }

    /* 3. Katman: KIZILELMA / Wingman Suru Gorev Tahsisi */
    swarm_rc = rtos_assign_swarm_task(required_role, fleet, fleet_count, &res.swarm_order);
    if (swarm_rc != SWARM_OK || !res.swarm_order.finma_approved) {
        res.status = MISSION_REJECT_SWARM;
        return res;
    }

    res.status = MISSION_OK;
    res.approved = true;
    return res;
}