#ifndef KAAN_FUEL_RESERVE_H
#define KAAN_FUEL_RESERVE_H

#include <stdint.h>

#define KAAN_FUEL_MIN_PCT 15U
#define KAAN_FUEL_RTB_PCT 25U

typedef struct {
    uint32_t fuel_pct;
    uint8_t  mission_ok;
    uint8_t  rtb_advisory;
    uint32_t reserve_margin_pct;
} kaan_fuel_status_t;

int kaan_eval_fuel_reserve(uint32_t fuel_pct, kaan_fuel_status_t *out);

#endif
