#include "kaan_window_guard.h"

int kaan_win_init(kaan_window_guard_t *wg) {
    uint32_t i;
    if (wg == 0) { return -1; }
    wg->head = 0U;
    wg->count = 0U;
    for (i = 0U; i < KAAN_WIN_CAP; ++i) {
        wg->samples[i] = 0U;
    }
    return 0;
}

int kaan_win_push(kaan_window_guard_t *wg, uint32_t value_milli) {
    if (wg == 0) { return -1; }
    wg->samples[wg->head] = value_milli;
    wg->head = (wg->head + 1U) % KAAN_WIN_CAP;
    if (wg->count < KAAN_WIN_CAP) {
        wg->count += 1U;
    }
    return 0;
}

uint32_t kaan_win_rcs_pass(const kaan_window_guard_t *wg) {
    uint32_t i;
    uint32_t pass = 0U;
    if (wg == 0) { return 0U; }
    for (i = 0U; i < wg->count; ++i) {
        if (wg->samples[i] <= KAAN_WIN_MAX_RCS_MILLI) {
            pass += 1U;
        }
    }
    return pass;
}
