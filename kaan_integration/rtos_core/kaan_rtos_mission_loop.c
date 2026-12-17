#include "kaan_rtos_mission_loop.h"
static uint32_t build_nominal_a429(void) {
    uint32_t w = 0x01U | (0x123U << 10U) | (0x03U << 29U);
    uint32_t tmp = w;
    uint32_t ones = 0U;
    while (tmp != 0U) { ones += (tmp & 1U); tmp >>= 1U; }
    if ((ones & 1U) == 0U) { w |= (1U << 31U); }
    return w;
}
mission_cycle_result_t kaan_rtos_execute_dual_bus_cycle(const uint16_t *bus_words, size_t bus_word_count, uint32_t arinc429_raw_word, const unified_cycle_input_t *base_core_in, wingman_role_t required_role, const rtos_wingman_node_t *fleet, size_t fleet_count) {
    mission_cycle_result_t res = { MISSION_REJECT_NULL, false, BUS_ERR_NULL_PTR, BUS_ERR_NULL_PTR, { false, 0U, CORE_REJECT_NULL, UNIFIED_PART_DAL_B_MISSION_CORE, 999U }, { 0U, 1000U, 0U, false, SWARM_ERR_NULL_PTR } };
    mil1553_frame_t frame;
    arinc429_word_t a429;
    unified_cycle_input_t core_in;
    uint8_t idx;
    if (bus_words == NULL || base_core_in == NULL || fleet == NULL) { return res; }
    res.bus_rc = decode_mil1553_packet(bus_words, bus_word_count, &frame);
    if (res.bus_rc != BUS_OK || !frame.finma_approved) { res.status = MISSION_REJECT_BUS; return res; }
    res.arinc429_rc = decode_arinc429_word(arinc429_raw_word, &a429);
    if (res.arinc429_rc != BUS_OK || !a429.finma_approved) { res.status = MISSION_REJECT_ARINC429; return res; }
    core_in = *base_core_in;
    core_in.core_frame.parity_ok = 1U;
    if (frame.risk_milli > core_in.core_frame.risk_milli) { core_in.core_frame.risk_milli = frame.risk_milli; }
    if (a429.risk_milli > core_in.core_frame.risk_milli) { core_in.core_frame.risk_milli = a429.risk_milli; }
    if (frame.word_count > 0U) {
        core_in.core_frame.raw_bus_word = frame.data_words[0];
        for (idx = 0U; idx < frame.word_count && idx < MIL1553_MAX_DATA_WORDS; idx++) {
            if (frame.data_words[idx] == 0xDEADU || frame.data_words[idx] == 0x0000U) { core_in.core_frame.raw_bus_word = frame.data_words[idx]; break; }
        }
    }
    res.core_out = kaan_rtos_unified_step(&core_in);
    if (!res.core_out.approved) { res.status = MISSION_REJECT_CORE; return res; }
    if (rtos_assign_swarm_task(required_role, fleet, fleet_count, &res.swarm_order) != SWARM_OK || !res.swarm_order.finma_approved) { res.status = MISSION_REJECT_SWARM; return res; }
    res.status = MISSION_OK;
    res.approved = true;
    return res;
}
mission_cycle_result_t kaan_rtos_execute_mission_cycle(const uint16_t *bus_words, size_t bus_word_count, const unified_cycle_input_t *base_core_in, wingman_role_t required_role, const rtos_wingman_node_t *fleet, size_t fleet_count) {
    return kaan_rtos_execute_dual_bus_cycle(bus_words, bus_word_count, build_nominal_a429(), base_core_in, required_role, fleet, fleet_count);
}
