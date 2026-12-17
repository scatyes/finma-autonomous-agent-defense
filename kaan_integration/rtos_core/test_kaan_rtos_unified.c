/* Proprietary & Confidential - Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 * Deterministic C Boundary Verification Suite for KAAN RTOS Unified Gate
 */
#include <stdio.h>
#include <assert.h>
#include "kaan_rtos_unified.h"

static unified_cycle_input_t make_nominal_input(void) {
    unified_cycle_input_t in;
    in.core_frame.raw_bus_word = 0x1234U;
    in.core_frame.parity_ok = 1U;
    in.core_frame.confidence_milli = 990U;
    in.core_frame.risk_milli = 10U;
    in.core_frame.sensor_div_mdeg = 400U;
    in.core_frame.door_ms = 1200U;
    in.core_frame.rcs.aspect_mdeg = 12000;
    in.core_frame.rcs.band = RCS_BAND_X;
    in.core_frame.rcs.base_rcs_milli = 100U;
    in.core_frame.rcs.bay_delta_milli = 80U;
    in.core_frame.rcs.emitter_leak_milli = 50U;
    in.core_frame.rcs.risk_milli = 10U;
    in.core_frame.rcs.confidence_milli = 990U;
    in.core_frame.rcs.emcon_active = 1U;
    in.flight_mode = UNIFIED_MODE_UNMANNED_6TH_GEN;
    in.target_partition = UNIFIED_PART_DAL_B_MISSION_CORE;
    in.write_request = false;
    in.datalink_lost = false;
    in.ast_signature_clean = true;
    return in;
}

int main(void) {
    unified_cycle_input_t in;
    unified_cycle_output_t out;

    /* 1. Nominal Gecis (stage_mask = 0x1F) */
    in = make_nominal_input();
    out = kaan_rtos_unified_step(&in);
    assert(out.approved == true);
    assert(out.stage_mask == 0x1FU);
    assert(out.core_status == CORE_OK);
    assert(out.action_code == 200U);

    /* 2. 0xDEAD Bus Reddi (stage_mask = 0x00) */
    in = make_nominal_input();
    in.core_frame.raw_bus_word = 0xDEADU;
    out = kaan_rtos_unified_step(&in);
    assert(out.approved == false);
    assert(out.stage_mask == 0x00U);
    assert(out.core_status == CORE_REJECT_BUS);
    assert(out.action_code == 999U);

    /* 3. 113 Milli Risk Reddi (stage_mask = 0x01) */
    in = make_nominal_input();
    in.core_frame.risk_milli = 113U;
    out = kaan_rtos_unified_step(&in);
    assert(out.approved == false);
    assert(out.stage_mask == 0x01U);
    assert(out.core_status == CORE_REJECT_RISK);
    assert(out.action_code == 999U);

    /* 4. 860 Milli Guven Reddi (stage_mask = 0x01) */
    in = make_nominal_input();
    in.core_frame.confidence_milli = 860U;
    out = kaan_rtos_unified_step(&in);
    assert(out.approved == false);
    assert(out.stage_mask == 0x01U);
    assert(out.core_status == CORE_REJECT_CONFIDENCE);
    assert(out.action_code == 999U);

    /* 5. RCS Butce Asimi Reddi (stage_mask = 0x0F) */
    in = make_nominal_input();
    in.core_frame.rcs.bay_delta_milli = 220U;
    in.core_frame.rcs.emitter_leak_milli = 80U;
    out = kaan_rtos_unified_step(&in);
    assert(out.approved == false);
    assert(out.stage_mask == 0x0FU);
    assert(out.core_status == CORE_REJECT_RCS);
    assert(out.action_code == 999U);

    /* 6. DAL-A Ucus Kontrol Yazma Karantinasi */
    in = make_nominal_input();
    in.target_partition = UNIFIED_PART_DAL_A_FLIGHT_CTRL;
    in.write_request = true;
    out = kaan_rtos_unified_step(&in);
    assert(out.approved == false);
    assert(out.stage_mask == 0x1FU);
    assert(out.routed_partition == UNIFIED_PART_DAL_B_MISSION_CORE);
    assert(out.action_code == 999U);

    printf("C_UNIFIED_VERIFY_OK: 6/6 deterministik C sinir testi sifir uyariyla gecti.\n");
    return 0;
}