/*
 * KAAN x FINMA Core v5.3 - MIL-STD-1553B & ARINC 429 Binary Decoder
 * Zero-Heap / MISRA-C Compliant Avionics Bus Parser
 * Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 */

#ifndef AVIONICS_BUS_DECODER_H
#define AVIONICS_BUS_DECODER_H

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

#define FINMA_TAU_THRESHOLD_MILLI 19U
#define MIL1553_MAX_DATA_WORDS    32U
#define BUS_OK                    0
#define BUS_ERR_NULL_PTR          -1
#define BUS_ERR_PARITY            -2
#define BUS_ERR_LENGTH            -3
#define BUS_ERR_INJECTION_BLOCKED -4

typedef struct {
    uint8_t  rt_address;
    bool     tr_bit;
    uint8_t  subaddress;
    uint8_t  word_count;
    uint16_t data_words[MIL1553_MAX_DATA_WORDS];
    uint16_t status_word;
    uint16_t risk_milli;
    bool     finma_approved;
} mil1553_frame_t;

typedef struct {
    uint8_t  label_octal;
    uint8_t  sdi;
    uint32_t data_field;
    uint8_t  ssm;
    bool     odd_parity_ok;
    uint16_t risk_milli;
    bool     finma_approved;
} arinc429_word_t;

int decode_mil1553_packet(const uint16_t *raw_words, size_t num_words, mil1553_frame_t *out_frame);
int decode_arinc429_word(uint32_t raw_word, arinc429_word_t *out_word);

#ifdef __cplusplus
}
#endif

#endif