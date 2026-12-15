#ifndef KAAN_HMAC_SEAL_H
#define KAAN_HMAC_SEAL_H

#include <stdint.h>

typedef struct {
    uint32_t seq;
    uint32_t value_milli;
    uint8_t  approved;
    uint8_t  reason_code;
    uint32_t tag;
} kaan_seal_frame_t;

uint32_t kaan_seal_compute_tag(uint32_t key, uint32_t seq, uint32_t value_milli, uint8_t approved, uint8_t reason_code);
int kaan_seal_verify_frame(uint32_t key, const kaan_seal_frame_t *frame);

#endif
