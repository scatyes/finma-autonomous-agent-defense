#ifndef KAAN_WINDOW_GUARD_H
#define KAAN_WINDOW_GUARD_H

#include <stdint.h>

#define KAAN_WIN_CAP 10U
#define KAAN_WIN_MAX_RCS_MILLI 250U

typedef struct {
    uint32_t samples[KAAN_WIN_CAP];
    uint32_t head;
    uint32_t count;
} kaan_window_guard_t;

int kaan_win_init(kaan_window_guard_t *wg);
int kaan_win_push(kaan_window_guard_t *wg, uint32_t value_milli);
uint32_t kaan_win_rcs_pass(const kaan_window_guard_t *wg);

#endif
