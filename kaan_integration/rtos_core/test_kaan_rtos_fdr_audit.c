#include <stdio.h>
#include <assert.h>
#include "kaan_rtos_fdr_audit.h"
static uint32_t mk_a429(uint8_t lbl, uint32_t dat, uint8_t ssm) {
    uint32_t w = (uint32_t)lbl | ((dat & 0x7FFFFU) << 10U) | ((uint32_t)(ssm & 0x03U) << 29U);
    uint32_t t = w, o = 0U;
    while (t != 0U) { o += (t & 1U); t >>= 1U; }
    if ((o & 1U) == 0U) { w |= (1U << 31U); }
    return w;
}
static unified_cycle_input_t mk_core(uint16_t conf) {
    unified_cycle_input_t in = { { 0x1234U, 1U, conf, 8U, 350U, 1100U, { 12000, RCS_BAND_X, 90U, 70U, 40U, 8U, conf, 1U } }, UNIFIED_MODE_UNMANNED_6TH_GEN, UNIFIED_PART_DAL_B_MISSION_CORE, false, false, true };
    return in;
}
int main(void) {
    kaan_rtos_blackbox_t bb;
    kaan_fdr_record_t latest;
    unified_cycle_input_t ok_in = mk_core(992U);
    unified_cycle_input_t rej_in = mk_core(860U);
    rtos_wingman_node_t fl[1] = { { 11U, ROLE_SEAD_SUPPRESSION, 80U, 90U, 950U, 992U } };
    uint16_t cmd = (uint16_t)((5U << 11) | (1U << 10) | (2U << 5) | 1U);
    uint16_t sts = (uint16_t)(5U << 11);
    uint16_t bus[3] = { cmd, 0x2468U, sts };
    uint32_t a429 = mk_a429(0x10U, 0x555U, 3U);
    mission_cycle_result_t r1, r2;
    assert(kaan_rtos_blackbox_init(&bb, 0x5A5A1234U) == 0);
    r1 = kaan_rtos_execute_dual_bus_cycle(bus, 3U, a429, &ok_in, ROLE_SEAD_SUPPRESSION, fl, 1U);
    assert(kaan_rtos_blackbox_record_cycle(&bb, &ok_in, &r1) == 0);
    assert(kaan_rtos_blackbox_verify_last(&bb) == 1);
    assert(kaan_fdr_latest(&bb.ring, &latest) == 0 && latest.approved == 1U);
    r2 = kaan_rtos_execute_dual_bus_cycle(bus, 3U, a429, &rej_in, ROLE_SEAD_SUPPRESSION, fl, 1U);
    assert(kaan_rtos_blackbox_record_cycle(&bb, &rej_in, &r2) == 0);
    assert(kaan_rtos_blackbox_verify_last(&bb) == 1);
    assert(kaan_fdr_latest(&bb.ring, &latest) == 0 && latest.approved == 0U);
    bb.last_seal.value_milli ^= 0x01U;
    assert(kaan_rtos_blackbox_verify_last(&bb) == 0);
    printf("FDR_SEAL_AUDIT_OK: 4/4 kriptografik kara kutu ve kurcalama tespiti C testi gecti.\n");
    return 0;
}
