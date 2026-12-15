#include "kaan_fdr_ring.h"

int kaan_fdr_init(kaan_fdr_ring_t *ring) {
    uint32_t i;
    if (ring == 0) { return -1; }
    ring->head = 0U;
    ring->count = 0U;
    ring->next_seq = 1U;
    for (i = 0U; i < KAAN_FDR_CAPACITY; ++i) {
        ring->slots[i].seq = 0U;
        ring->slots[i].effective_rcs_milli = 0U;
        ring->slots[i].approved = 0U;
        ring->slots[i].reason_code = 0U;
        ring->slots[i].band = 0U;
        ring->slots[i].reserved = 0U;
    }
    return 0;
}

int kaan_fdr_push(kaan_fdr_ring_t *ring, uint32_t rcs_milli, uint8_t approved, uint8_t reason_code, uint8_t band) {
    kaan_fdr_record_t *slot;
    if (ring == 0) { return -1; }
    slot = &ring->slots[ring->head];
    slot->seq = ring->next_seq;
    slot->effective_rcs_milli = rcs_milli;
    slot->approved = (approved != 0U) ? 1U : 0U;
    slot->reason_code = reason_code;
    slot->band = band;
    slot->reserved = 0U;
    ring->next_seq += 1U;
    ring->head = (ring->head + 1U) % KAAN_FDR_CAPACITY;
    if (ring->count < KAAN_FDR_CAPACITY) {
        ring->count += 1U;
    }
    return 0;
}

int kaan_fdr_latest(const kaan_fdr_ring_t *ring, kaan_fdr_record_t *out) {
    uint32_t idx;
    if ((ring == 0) || (out == 0) || (ring->count == 0U)) { return -1; }
    idx = (ring->head == 0U) ? (KAAN_FDR_CAPACITY - 1U) : (ring->head - 1U);
    *out = ring->slots[idx];
    return 0;
}
