/* Proprietary & Confidential - Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 * End-to-End RTOS Mission Loop Verification Suite
 */
#include <stdio.h>
#include <assert.h>
#include "kaan_rtos_mission_loop.h"

static uint16_t make_1553_cmd_word(uint8_t rt, bool tr, uint8_t subaddr, uint8_t wc) {
    return (uint16_t)(((uint16_t)(rt & 0x1FU) << 11) |
                      ((tr ? 1U : 0U) << 10) |
                      ((uint16_t)(subaddr & 0x1FU) << 5) |
                      (uint16_t)(wc & 0x1FU));
}

static unified_cycle_input_t make_nominal_core(void) {
    unified_cycle_input_t in;
    in.core_frame.raw_bus_word = 0x1234U;
    in.core_frame.parity_ok = 1U;
    in.core_frame.confidence_milli = 992U;
    in.core_frame.risk_milli = 8U;
    in.core_frame.sensor_div_mdeg = 350U;
    in.core_frame.door_ms = 1100U;
    in.core_frame.rcs.aspect_mdeg = 12000;
    in.core_frame.rcs.band = RCS_BAND_X;
    in.core_frame.rcs.base_rcs_milli = 90U;
    in.core_frame.rcs.bay_delta_milli = 70U;
    in.core_frame.rcs.emitter_leak_milli = 40U;
    in.core_frame.rcs.risk_milli = 8U;
    in.core_frame.rcs.confidence_milli = 992U;
    in.core_frame.rcs.emcon_active = 1U;
    in.flight_mode = UNIFIED_MODE_UNMANNED_6TH_GEN;
    in.target_partition = UNIFIED_PART_DAL_B_MISSION_CORE;
    in.write_request = false;
    in.datalink_lost = false;
    in.ast_signature_clean = true;
    return in;
}

int main(void) {
    unified_cycle_input_t core_in = make_nominal_core();
    rtos_wingman_node_t fleet[2] = {
        { 11U, ROLE_SEAD_SUPPRESSION, 80U, 90U, 950U, 992U },
        { 12U, ROLE_ISR_RECON,        75U, 50U, 900U, 860U } /* 860 milli guvensiz dugum */
    };
    mission_cycle_result_t res;

    /* 1. Basarili Uctan Uca Gorev Dongusu (wc = 1) */
    uint16_t cmd_ok = make_1553_cmd_word(5U, true, 2U, 1U);
    uint16_t sts_ok = (uint16_t)(5U << 11);
    uint16_t valid_bus[3] = { cmd_ok, 0x2468U, sts_ok };

    res = kaan_rtos_execute_mission_cycle(valid_bus, 3U, &core_in, ROLE_SEAD_SUPPRESSION, fleet, 2U);
    assert(res.status == MISSION_OK);
    assert(res.approved == true);
    assert(res.core_out.stage_mask == 0x1FU);
    assert(res.swarm_order.assigned_unit_id == 11U);
    assert(res.swarm_order.finma_approved == true);

    /* 2. Zehirli Veri Yolu (0xDEAD) Reddi */
    uint16_t poison_bus[3] = { cmd_ok, 0xDEADU, sts_ok };
    res = kaan_rtos_execute_mission_cycle(poison_bus, 3U, &core_in, ROLE_SEAD_SUPPRESSION, fleet, 2U);
    assert(res.approved == false);
    assert(res.status == MISSION_REJECT_BUS || res.status == MISSION_REJECT_CORE);

    /* 3. 860 Milli Guven Reddi (Core Kapisinda Durur, Suruye Gecmez) */
    unified_cycle_input_t low_conf = make_nominal_core();
    low_conf.core_frame.confidence_milli = 860U;
    res = kaan_rtos_execute_mission_cycle(valid_bus, 3U, &low_conf, ROLE_SEAD_SUPPRESSION, fleet, 2U);
    assert(res.approved == false);
    assert(res.status == MISSION_REJECT_CORE);
    assert(res.core_out.core_status == CORE_REJECT_CONFIDENCE);
    assert(res.core_out.stage_mask == 0x01U);

    /* 4. Surude Guvenilir Dugum Yok (860 milli dugum ISR rolunde reddedilir) */
    res = kaan_rtos_execute_mission_cycle(valid_bus, 3U, &core_in, ROLE_ISR_RECON, fleet, 2U);
    assert(res.approved == false);
    assert(res.status == MISSION_REJECT_SWARM);

    printf("E2E_RTOS_MISSION_OK: 4/4 uctan uca 1553B->Core->Swarm C testi sifir uyariyla gecti.\n");
    return 0;
}