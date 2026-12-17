#ifndef KAAN_RTOS_FDR_AUDIT_H
#define KAAN_RTOS_FDR_AUDIT_H
#include <stdint.h>
#include <stdbool.h>
#include "kaan_rtos_mission_loop.h"
#include "../../kaan_fdr_ring.h"
#include "../../kaan_hmac_seal.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef struct {
    kaan_fdr_ring_t ring;
    kaan_seal_frame_t last_seal;
    uint32_t audit_key;
} kaan_rtos_blackbox_t;
int kaan_rtos_blackbox_init(kaan_rtos_blackbox_t *bb, uint32_t audit_key);
int kaan_rtos_blackbox_record_cycle(kaan_rtos_blackbox_t *bb, const unified_cycle_input_t *in, const mission_cycle_result_t *res);
int kaan_rtos_blackbox_verify_last(const kaan_rtos_blackbox_t *bb);
#ifdef __cplusplus
}
#endif
#endif
