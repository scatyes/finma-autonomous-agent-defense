#include "kaan_rtos_fdr_audit.h"
int kaan_rtos_blackbox_init(kaan_rtos_blackbox_t *bb, uint32_t audit_key) {
    if (bb == 0) { return -1; }
    bb->audit_key = audit_key;
    bb->last_seal.seq = 0U;
    bb->last_seal.value_milli = 0U;
    bb->last_seal.approved = 0U;
    bb->last_seal.reason_code = 0U;
    bb->last_seal.tag = 0U;
    return kaan_fdr_init(&bb->ring);
}
int kaan_rtos_blackbox_record_cycle(kaan_rtos_blackbox_t *bb, const unified_cycle_input_t *in, const mission_cycle_result_t *res) {
    uint32_t metric_milli;
    uint8_t approved_u8;
    uint8_t reason_u8;
    uint8_t band_u8;
    uint32_t seq;
    if (bb == 0 || in == 0 || res == 0) { return -1; }
    metric_milli = (uint32_t)in->core_frame.rcs.base_rcs_milli + (uint32_t)in->core_frame.rcs.bay_delta_milli + (uint32_t)in->core_frame.rcs.emitter_leak_milli;
    approved_u8 = res->approved ? 1U : 0U;
    reason_u8 = (uint8_t)(((uint8_t)res->status << 4U) | ((uint8_t)res->core_out.core_status & 0x0FU));
    band_u8 = (uint8_t)in->core_frame.rcs.band;
    if (kaan_fdr_push(&bb->ring, metric_milli, approved_u8, reason_u8, band_u8) != 0) { return -2; }
    seq = bb->ring.next_seq - 1U;
    bb->last_seal.seq = seq;
    bb->last_seal.value_milli = metric_milli;
    bb->last_seal.approved = approved_u8;
    bb->last_seal.reason_code = reason_u8;
    bb->last_seal.tag = kaan_seal_compute_tag(bb->audit_key, seq, metric_milli, approved_u8, reason_u8);
    return 0;
}
int kaan_rtos_blackbox_verify_last(const kaan_rtos_blackbox_t *bb) {
    if (bb == 0) { return -1; }
    return kaan_seal_verify_frame(bb->audit_key, &bb->last_seal);
}
