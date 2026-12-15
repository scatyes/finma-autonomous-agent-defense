#include "kaan_hmac_seal.h"

static uint32_t mix_u32(uint32_t acc, uint32_t v) {
    uint32_t i;
    for (i = 0U; i < 4U; ++i) {
        uint32_t b = (v >> (i * 8U)) & 0xFFU;
        acc ^= b;
        acc *= 16777619U;
    }
    return acc;
}

uint32_t kaan_seal_compute_tag(uint32_t key, uint32_t seq, uint32_t value_milli, uint8_t approved, uint8_t reason_code) {
    uint32_t h = 2166136261U;
    h = mix_u32(h, key ^ 0x36363636U);
    h = mix_u32(h, seq);
    h = mix_u32(h, value_milli);
    h = mix_u32(h, ((uint32_t)approved << 8U) | (uint32_t)reason_code);
    h = mix_u32(h, key ^ 0x5C5C5C5CU);
    return h;
}

int kaan_seal_verify_frame(uint32_t key, const kaan_seal_frame_t *frame) {
    uint32_t expected;
    if (frame == 0) { return -1; }
    expected = kaan_seal_compute_tag(key, frame->seq, frame->value_milli, frame->approved, frame->reason_code);
    return (expected == frame->tag) ? 1 : 0;
}
