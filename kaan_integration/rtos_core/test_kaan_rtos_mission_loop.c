#include <stdio.h>
#include <assert.h>
#include "kaan_rtos_mission_loop.h"
static uint32_t mk_a429(uint8_t lbl, uint32_t dat, uint8_t ssm, bool ok_p) {
    uint32_t w = (uint32_t)lbl | ((dat & 0x7FFFFU) << 10U) | ((uint32_t)(ssm & 0x03U) << 29U);
    uint32_t t = w;
    uint32_t o = 0U;
    while (t != 0U) { o += (t & 1U); t >>= 1U; }
    if ((o & 1U) == 0U) { w |= (1U << 31U); }
    return ok_p ? w : (w ^ (1U << 31U));
}
static unified_cycle_input_t mk_core(void) {
    unified_cycle_input_t in = { { 0x1234U, 1U, 992U, 8U, 350U, 1100U, { 12000, RCS_BAND_X, 90U, 70U, 40U, 8U, 992U, 1U } }, UNIFIED_MODE_UNMANNED_6TH_GEN, UNIFIED_PART_DAL_B_MISSION_CORE, false, false, true };
    return in;
}
int main(void) {
    unified_cycle_input_t ci = mk_core();
    unified_cycle_input_t lc = mk_core();
    rtos_wingman_node_t fl[2] = { { 11U, ROLE_SEAD_SUPPRESSION, 80U, 90U, 950U, 992U }, { 12U, ROLE_SEAD_SUPPRESSION, 75U, 50U, 900U, 990U } };
    uint16_t cmd = (uint16_t)((5U << 11) | (1U << 10) | (2U << 5) | 1U);
    uint16_t sts = (uint16_t)(5U << 11);
    uint16_t ok_b[3] = { cmd, 0x2468U, sts };
    uint16_t bad_b[3] = { cmd, 0xDEADU, sts };
    uint32_t ok_a = mk_a429(0x10U, 0x555U, 3U, true);
    uint32_t bad_p = mk_a429(0x10U, 0x555U, 3U, false);
    uint32_t bad_s = mk_a429(0x10U, 0x555U, 0U, true);
    lc.core_frame.confidence_milli = 860U;
    assert(kaan_rtos_execute_dual_bus_cycle(ok_b, 3U, ok_a, &ci, ROLE_SEAD_SUPPRESSION, fl, 2U).status == MISSION_OK);
    assert(!kaan_rtos_execute_dual_bus_cycle(bad_b, 3U, ok_a, &ci, ROLE_SEAD_SUPPRESSION, fl, 2U).approved);
    assert(kaan_rtos_execute_dual_bus_cycle(ok_b, 3U, bad_p, &ci, ROLE_SEAD_SUPPRESSION, fl, 2U).status == MISSION_REJECT_ARINC429);
    assert(kaan_rtos_execute_dual_bus_cycle(ok_b, 3U, bad_s, &ci, ROLE_SEAD_SUPPRESSION, fl, 2U).status == MISSION_REJECT_ARINC429);
    assert(kaan_rtos_execute_dual_bus_cycle(ok_b, 3U, ok_a, &lc, ROLE_SEAD_SUPPRESSION, fl, 2U).core_out.core_status == CORE_REJECT_CONFIDENCE);
    assert(kaan_rtos_execute_dual_bus_cycle(ok_b, 3U, ok_a, &ci, ROLE_ISR_RECON, fl, 2U).status == MISSION_REJECT_SWARM);
    printf("E2E_DUAL_BUS_OK: 6/6 C testi sifir uyariyla gecti.\n");
    return 0;
}
