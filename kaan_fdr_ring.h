#ifndef KAAN_FDR_RING_H
#define KAAN_FDR_RING_H

#include <stdint.h>

#define KAAN_FDR_CAPACITY 64U

typedef struct {
    uint32_t seq;
    uint32_t effective_rcs_milli;
    uint8_t  approved;
    uint8_t  reason_code;
    uint8_t  band;
    uint8_t  reserved;
} kaan_fdr_record_t;

typedef struct {
    kaan_fdr_record_t slots[KAAN_FDR_CAPACITY];
    uint32_t head;
    uint32_t count;
    uint32_t next_seq;
} kaan_fdr_ring_t;

int kaan_fdr_init(kaan_fdr_ring_t *ring);
int kaan_fdr_push(kaan_fdr_ring_t *ring, uint32_t rcs_milli, uint8_t approved, uint8_t reason_code, uint8_t band);
int kaan_fdr_latest(const kaan_fdr_ring_t *ring, kaan_fdr_record_t *out);

#endif
