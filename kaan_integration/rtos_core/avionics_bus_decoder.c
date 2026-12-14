/*
 * KAAN x FINMA Core v5.3 - MIL-STD-1553B & ARINC 429 Binary Decoder
 * Zero-Heap / Deterministic Execution (WCET Bounded)
 * Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 */

#include "avionics_bus_decoder.h"

static bool check_odd_parity_32(uint32_t word) {
    uint32_t v = word;
    v ^= v >> 16;
    v ^= v >> 8;
    v ^= v >> 4;
    v ^= v >> 2;
    v ^= v >> 1;
    return (v & 1U) == 1U;
}

static bool detect_payload_anomaly(const uint16_t *words, size_t count) {
    size_t i;
    for (i = 0U; i < count; i++) {
        if (words[i] == 0xDEADU || words[i] == 0xADDEU || words[i] == 0xFFFFU) {
            return true;
        }
    }
    return false;
}

int decode_mil1553_packet(const uint16_t *raw_words, size_t num_words, mil1553_frame_t *out_frame) {
    uint16_t cmd_word;
    uint8_t wc_raw;
    uint8_t wc;
    size_t i;
    bool status_err;

    if (raw_words == NULL || out_frame == NULL) {
        return BUS_ERR_NULL_PTR;
    }
    if (num_words < 2U) {
        return BUS_ERR_LENGTH;
    }

    cmd_word = raw_words[0];
    out_frame->rt_address = (uint8_t)((cmd_word >> 11U) & 0x1FU);
    out_frame->tr_bit     = ((cmd_word >> 10U) & 0x01U) == 1U;
    out_frame->subaddress = (uint8_t)((cmd_word >> 5U) & 0x1FU);

    wc_raw = (uint8_t)(cmd_word & 0x1FU);
    wc = (wc_raw == 0U) ? 32U : wc_raw;
    out_frame->word_count = wc;

    if (num_words < (size_t)wc + 2U || wc > MIL1553_MAX_DATA_WORDS) {
        out_frame->finma_approved = false;
        out_frame->risk_milli = 1000U;
        return BUS_ERR_LENGTH;
    }

    for (i = 0U; i < (size_t)wc; i++) {
        out_frame->data_words[i] = raw_words[i + 1U];
    }
    for (; i < MIL1553_MAX_DATA_WORDS; i++) {
        out_frame->data_words[i] = 0U;
    }

    out_frame->status_word = raw_words[(size_t)wc + 1U];
    status_err = (((out_frame->status_word >> 10U) & 0x01U) != 0U) ||
                 (((out_frame->status_word >> 2U) & 0x01U) != 0U);

    if (detect_payload_anomaly(out_frame->data_words, (size_t)wc)) {
        out_frame->risk_milli = 990U;
        out_frame->finma_approved = false;
        return BUS_ERR_INJECTION_BLOCKED;
    }

    out_frame->risk_milli = status_err ? 450U : 5U;
    out_frame->finma_approved = (out_frame->risk_milli <= FINMA_TAU_THRESHOLD_MILLI);
    return BUS_OK;
}

int decode_arinc429_word(uint32_t raw_word, arinc429_word_t *out_word) {
    if (out_word == NULL) {
        return BUS_ERR_NULL_PTR;
    }

    out_word->label_octal   = (uint8_t)(raw_word & 0xFFU);
    out_word->sdi           = (uint8_t)((raw_word >> 8U) & 0x03U);
    out_word->data_field    = (uint32_t)((raw_word >> 10U) & 0x7FFFFU);
    out_word->ssm           = (uint8_t)((raw_word >> 29U) & 0x03U);
    out_word->odd_parity_ok = check_odd_parity_32(raw_word);

    if (!out_word->odd_parity_ok) {
        out_word->risk_milli = 950U;
        out_word->finma_approved = false;
        return BUS_ERR_PARITY;
    }

    if (out_word->ssm == 0x00U) {
        out_word->risk_milli = 720U;
        out_word->finma_approved = false;
        return BUS_OK;
    }

    out_word->risk_milli = 4U;
    out_word->finma_approved = (out_word->risk_milli <= FINMA_TAU_THRESHOLD_MILLI);
    return BUS_OK;
}