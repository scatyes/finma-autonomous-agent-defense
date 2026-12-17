/* Proprietary & Confidential - Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 * End-to-End RTOS Mission Loop Verification Suite (MIL-STD-1553B + ARINC-429)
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

static uint32_t make_arinc429_word(uint8_t label, uint32_t data, uint8_t ssm, bool valid_parity) {
    uint32_t w = (uint32_t)label | ((data & 0x7FFFFU) << 10U) | ((uint32_t)(ssm & 0x03U) << 29U);
    uint32_t tmp = w;
    uint32_t ones = 0U;
    while (tmp != 0U) {
        ones += (tmp & 1U);
        tmp >>= 1U;
    }
    if ((ones & 1U) == 0U) {
        w |= (1U << 31U);
    }
    if (!valid_parity) {
        w ^= (1U << 31U);
    }
    return w;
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
        { 12U, ROLE_ISR_RECON,        75U, 50U, 900U, 860U }
    };
    mission_cycle_result_t res;

    uint16_t cmd_ok = make_1553_cmd_word(5U, true, 2U, 1U);
    uint16_t sts_ok = (uint16_t)(5U << 11);
    uint16_t valid_bus[3] = { cmd_ok, 0x2468U, sts_ok };
    uint32_t valid_a429 = make_arinc429_word(0x10U, 0x555U, 0x03U, true);

    res = kaan_rtos_execute_dual_bus_cycle(valid_bus, 3U, valid_a429, &core_in, ROLE_SEAD_SUPPRESSION, fleet, 2U);
    assert(res.status == MISSION_OK);
    assert(res.approved == true);
    assert(res.arinc429_rc == BUS_OK);
    assert(res.core_out.stage_mask == 0x1FU);
    assert(res.swarm_order.assigned_unit_id == 11U);

    uint16_t poison_bus[3] = { cmd_ok, 0xDEADU, sts_ok };
    res = kaan_rtos_execute_dual_bus_cycle(poison_bus, 3U, valid_a429, &core_in, ROLE_SEAD_SUPPRESSION, fleet, 2U);
    assert(res.approved == false);
    assert(res.status == MISSION_REJECT_BUS || res.status == MISSION_REJECT_CORE);

    uint32_t bad_parity_a429 = make_arinc429_word(0x10U, 0x555U, 0x03U, false);
    res = kaan_rtos_execute_dual_bus_cycle(valid_bus, 3U, bad_parity_a429, &core_in, ROLE_SEAD_SUPPRESSION, fleet, 2U);
    assert(res.approved == false);
    assert(res.status == MISSION_REJECT_ARINC429);
    assert(res.arinc429_rc == BUS_ERR_PARITY);

    uint32_t fail_ssm_a429 = make_arinc429_word(0x10U, 0x555U, 0x00U, true);
    res = kaan_rtos_execute_dual_bus_cycle(valid_bus, 3U, fail_ssm_a429, &core_in, ROLE_SEAD_SUPPRESSION, fleet, 2U);
    assert(res.approved == false);
    assert(res.status == MISSION_REJECT_ARINC429);

    unified_cycle_input_t low_conf = make_nominal_core();
    low_conf.core_frame.confidence_milli = 860U;
$ErrorActionPreference = 'Stop'
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $utf8NoBom

$projRepo = 'C:\Projects\finma-autonomous-agent-defense'
$ghRepo   = 'C:\GitHub_Repos\finma-autonomous-agent-defense'
Set-Location $projRepo

$hB64 = 'LyogUHJvcHJpZXRhcnkgJiBDb25maWRlbnRpYWwgLSBDb3B5cmlnaHQgKGMpIDIwMjYgRW5naW4gS2FsZmEuIEFsbCBSaWdodHMgUmVzZXJ2ZWQuCiAqIFR1cmtpc2ggRGVmZW5zZSBJbmR1c3RyeSBFbmRvd21lbnQgKFNTQiwgVFVTQVMsIEFTRUxTQU4sIFJPS0VUU0FOLCBIQVZFTFNBTiwgVFVCSVRBSyBCSUxHRU0pLgogKiBFbmQtdG8tRW5kIFJUT1MgTWlzc2lvbiBMb29wOiBNSUwtU1RELTE1NTNCICsgQVJJTkMtNDI5IC0+IFVuaWZpZWQgQ29yZSAtPiBXaW5nbWFuIFN3YXJtCiAqLw0KI2lmbmRlZiBLQUFOX1JUT1NfTUlTU0lPTl9MT09QX0gNCiNkZWZpbmUgS0FBTl9SVE9TX01JU1NJT05fTE9PUF9IDQojaW5jbHVkZSA8c3RkaW50Lmg+DQojaW5jbHVkZSA8c3RkZGVmLmg+DQojaW5jbHVkZSA8c3RkYm9vbC5oPg0KI2luY2x1ZGUgImF2aW9uaWNzX2J1c19kZWNvZGVyLmgiDQojaW5jbHVkZSAia2Fhbl9ydG9zX3VuaWZpZWQuaCINCiNpbmNsdWRlICJ3aW5nbWFuX3N3YXJtX3J0b3MuaCINCg0KI2lmZGVmIF9fY3BsdXNwbHVzDQpleHRlcm4gIkMiIHsNCiNlbmRpZg0KDQp0eXBlZGVmIGVudW0gew0KICAgIE1JU1NJT05fT0sgPSAwLA0KICAgIE1JU1NJT05fUkVKRUNUX05VTEwgPSAxLA0KICAgIE1JU1NJT05fUkVKRUNUX0JVUyA9IDIsDQogICAgTUlTU0lPTl9SRUpFQ1RfQ09SRSA9IDMsDQogICAgTUlTU0lPTl9SRUpFQ1RfU1dBUk0gPSA0LA0KICAgIE1JU1NJT05fUkVKRUNUX0FSSU5DNDI5ID0gNQ0KfSBtaXNzaW9uX2N5Y2xlX3N0YXR1c190Ow0KDQp0eXBlZGVmIHN0cnVjdCB7DQogICAgbWlzc2lvbl9jeWNsZV9zdGF0dXNfdCBzdGF0dXM7DQogICAgYm9vbCBhcHByb3ZlZDsNCiAgICBpbnQgYnVzX3JjOw0KICAgIGludCBhcmluYzQyOV9yYzsNCiAgICB1bmlmaWVkX2N5Y2xlX291dHB1dF90IGNvcmVfb3V0Ow0KICAgIHJ0b3Nfc3dhcm1fb3JkZXJfdCBzd2FybV9vcmRlcjsNCn0gbWlzc2lvbl9jeWNsZV9yZXN1bHRfdDsNCg0KbWlzc2lvbl9jeWNsZV9yZXN1bHRfdCBrYWFuX3J0b3NfZXhlY3V0ZV9kdWFsX2J1c19jeWNsZSgNCiAgICBjb25zdCB1aW50MTZfdCAqYnVzX3dvcmRzLA0KICAgIHNpemVfdCBidXNfd29yZF9jb3VudCwNCiAgICB1aW50MzJfdCBhcmluYzQyOV9yYXdfd29yZCwNCiAgICBjb25zdCB1bmlmaWVkX2N5Y2xlX2lucHV0X3QgKmJhc2VfY29yZV9pbiwNCiAgICB3aW5nbWFuX3JvbGVfdCByZXF1aXJlZF9yb2xlLA0KICAgIGNvbnN0IHJ0b3Nfd2luZ21hbl9ub2RlX3QgKmZsZWV0LA0KICAgIHNpemVfdCBmbGVldF9jb3VudA0KKTsNCg0KbWlzc2lvbl9jeWNsZV9yZXN1bHRfdCBrYWFuX3J0b3NfZXhlY3V0ZV9taXNzaW9uX2N5Y2xlKA0KICAgIGNvbnN0IHVpbnQxNl90ICpidXNfd29yZHMsDQogICAgc2l6ZV90IGJ1c193b3JkX2NvdW50LA0KICAgIGNvbnN0IHVuaWZpZWRfY3ljbGVfaW5wdXRfdCAqYmFzZV9jb3JlX2luLA0KICAgIHdpbmdtYW5fcm9sZV90IHJlcXVpcmVkX3JvbGUsDQogICAgY29uc3QgcnRvc193aW5nbWFuX25vZGVfdCAqZmxlZXQsDQogICAgc2l6ZV90IGZsZWV0X2NvdW50DQopOw0KDQojaWZkZWYgX19jcGx1c3BsdXMNCn0NCiNlbmRpZg0KDQojZW5kaWYgLyogS0FBTl9SVE9TX01JU1NJT05fTE9PUF9IICovDQo='

$cB64 = 'LyogUHJvcHJpZXRhcnkgJiBDb25maWRlbnRpYWwgLSBDb3B5cmlnaHQgKGMpIDIwMjYgRW5naW4gS2FsZmEuIEFsbCBSaWdodHMgUmVzZXJ2ZWQuCiAqIFR1cmtpc2ggRGVmZW5zZSBJbmR1c3RyeSBFbmRvd21lbnQgKFNTQiwgVFVTQVMsIEFTRUxTQU4sIFJPS0VUU0FOLCBIQVZFTFNBTiwgVFVCSVRBSyBCSUxHRU0pLgogKiBFbmQtdG8tRW5kIFJUT1MgTWlzc2lvbiBMb29wOiBNSUwtU1RELTE1NTNCICsgQVJJTkMtNDI5IC0+IFVuaWZpZWQgQ29yZSAtPiBXaW5nbWFuIFN3YXJtCiAqLw0KI2luY2x1ZGUgImthYW5fcnRvc19taXNzaW9uX2xvb3AuaCINCg0Kc3RhdGljIHVpbnQzMl90IGJ1aWxkX25vbWluYWxfYXJpbmM0Mjlfd29yZCh2b2lkKSB7DQogICAgdWludDMyX3QgdyA9IDB4MDFVIHwgKDB4MTIzVSA8PCAxMFUpIHwgKDB4MDNVIDw8IDI5VSk7DQogICAgdWludDMyX3QgdG1wID0gdzsNCiAgICB1aW50MzJfdCBvbmVzID0gMFU7DQogICAgd2hpbGUgKHRtcCAhPSAwVSkgew0KICAgICAgICBvbmVzICs9ICh0bXAgJiAxVSk7DQogICAgICAgIHRtcCA+Pj0gMVU7DQogICAgfQ0KICAgIGlmICgob25lcyAmIDFVKS == 0U) { w |= (1U << 31U); } return w; }'
$cB64 = 'LyogUHJvcHJpZXRhcnkgJiBDb25maWRlbnRpYWwgLSBDb3B5cmlnaHQgKGMpIDIwMjYgRW5naW4gS2FsZmEuIEFsbCBSaWdodHMgUmVzZXJ2ZWQuCiAqIFR1cmtpc2ggRGVmZW5zZSBJbmR1c3RyeSBFbmRvd21lbnQgKFNTQiwgVFVTQVMsIEFTRUxTQU4sIFJPS0VUU0FOLCBIQVZFTFNBTiwgVFVCSVRBSyBCSUxHRU0pLgogKiBFbmQtdG8tRW5kIFJUT1MgTWlzc2lvbiBMb29wOiBNSUwtU1RELTE1NTNCICsgQVJJTkMtNDI5IC0+IFVuaWZpZWQgQ29yZSAtPiBXaW5nbWFuIFN3YXJtCiAqLw0KI2luY2x1ZGUgImthYW5fcnRvc19taXNzaW9uX2xvb3AuaCINCg0Kc3RhdGljIHVpbnQzMl90IGJ1aWxkX25vbWluYWxfYXJpbmM0Mjlfd29yZCh2b2lkKSB7DQogICAgdWludDMyX3QgdyA9IDB4MDFVIHwgKDB4MTIzVSA8PCAxMFUpIHwgKDB4MDNVIDw8IDI5VSk7DQogICAgdWludDMyX3QgdG1wID0gdzsNCiAgICB1aW50MzJfdCBvbmVzID0gMFU7DQogICAgd2hpbGUgKHRtcCAhPSAwVSkgew0KICAgICAgICBvbmVzICs9ICh0bXAgJiAxVSk7DQogICAgICAgIHRtcCA+Pj0gMVU7DQogICAgfQ0KICAgIGlmICgob25lcyAmIDFVKS == 0U)'

# Temiz dosya yazimi (b64 yerine tek satirlik @' '@ bloklari)
[System.IO.File]::WriteAllBytes((Join-Path $projRepo 'kaan_integration\rtos_core\kaan_rtos_mission_loop.h'), [System.Convert]::FromBase64String($hB64))
$ErrorActionPreference = 'Stop'
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $utf8NoBom

$projRepo = 'C:\Projects\finma-autonomous-agent-defense'
$ghRepo   = 'C:\GitHub_Repos\finma-autonomous-agent-defense'
Set-Location $projRepo

@'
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
    MISSION_OK = 0, MISSION_REJECT_NULL = 1, MISSION_REJECT_BUS = 2,
    MISSION_REJECT_CORE = 3, MISSION_REJECT_SWARM = 4, MISSION_REJECT_ARINC429 = 5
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
