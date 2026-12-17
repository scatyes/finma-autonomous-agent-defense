#ifndef KAAN_RTOS_MISSION_LOOP_H
#define KAAN_RTOS_MISSION_LOOP_H
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include "avionics_bus_decoder.h"
#include "kaan_rtos_unified.h"
#include "wingman_swarm_rtos.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef enum {
    MISSION_OK = 0,
    MISSION_REJECT_NULL = 1,
    MISSION_REJECT_BUS = 2,
    MISSION_REJECT_CORE = 3,
    MISSION_REJECT_SWARM = 4,
    MISSION_REJECT_ARINC429 = 5
} mission_cycle_status_t;
typedef struct {
    mission_cycle_status_t status;
    bool approved;
    int bus_rc;
    int arinc429_rc;
    unified_cycle_output_t core_out;
    rtos_swarm_order_t swarm_order;
} mission_cycle_result_t;
mission_cycle_result_t kaan_rtos_execute_dual_bus_cycle(const uint16_t *bus_words, size_t bus_word_count, uint32_t arinc429_raw_word, const unified_cycle_input_t *base_core_in, wingman_role_t required_role, const rtos_wingman_node_t *fleet, size_t fleet_count);
mission_cycle_result_t kaan_rtos_execute_mission_cycle(const uint16_t *bus_words, size_t bus_word_count, const unified_cycle_input_t *base_core_in, wingman_role_t required_role, const rtos_wingman_node_t *fleet, size_t fleet_count);
#ifdef __cplusplus
}
#endif
#endif
