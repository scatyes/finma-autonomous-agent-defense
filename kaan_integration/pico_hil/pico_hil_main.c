/*
 * KAAN x FINMA Core - Raspberry Pi Pico Bare-Metal HIL Target
 * Deterministic Fail-Closed Gate + Dual-Bus (1553B/ARINC-429) + 64-Slot FDR
 * Copyright (c) 2026 Engin Kalfa - Turkish Defense Industry Endowment
 */

#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "pico/stdlib.h"
#include "hardware/timer.h"
#include "hardware/gpio.h"
#include "kaan_rtos_mission_loop.h"
#include "kaan_rtos_fdr_audit.h"

#ifndef PICO_DEFAULT_LED_PIN
#define PICO_DEFAULT_LED_PIN 25U
#endif

#define INTERLOCK_GPIO_PIN PICO_DEFAULT_LED_PIN
#define LINE_BUF_SIZE      160U

static rtos_fdr_ring_t g_fdr_ring;

static void set_hardware_interlock(bool approved) {
    gpio_put(INTERLOCK_GPIO_PIN, approved ? 1 : 0);
}

static void handle_command(const char *line) {
    unsigned int w0 = 0U, w1 = 0U, w2 = 0U, a429 = 0U;
    unsigned int risk_m = 999U, conf_m = 0U, rcs_m = 999U;

    if (strncmp(line, "PING", 4U) == 0) {
        printf("PONG KAAN_FINMA_PICO_HIL v5.3 TAU=19 CONF=985 SLOTS=%u\n", (unsigned int)g_fdr_ring.count);
        return;
    }
    if (strncmp(line, "AUDIT", 5U) == 0) {
        int arc = rtos_fdr_verify_chain(&g_fdr_ring);
        printf("FDR_AUDIT rc=%d status=%s count=%u\n",
               arc, (arc == FDR_AUDIT_OK) ? "FDR_SEAL_AUDIT_OK" : "FDR_TAMPER_DETECTED",
               (unsigned int)g_fdr_ring.count);
        return;
    }
    if (sscanf(line, "CYCLE %x %x %x %x %u %u %u", &w0, &w1, &w2, &a429, &risk_m, &conf_m, &rcs_m) == 7) {
        uint16_t bus_words[3] = { (uint16_t)w0, (uint16_t)w1, (uint16_t)w2 };
        unified_cycle_input_t ci = {
            { (uint16_t)w1, 1U, (uint16_t)conf_m, (uint16_t)risk_m, 350U, 1100U,
              { 12000, RCS_BAND_X, 90U, 70U, 40U, (uint16_t)risk_m, (uint16_t)conf_m, 1U } },
            UNIFIED_MODE_UNMANNED_6TH_GEN,
            UNIFIED_PART_DAL_B_MISSION_CORE,
            false, false, true
        };
        rtos_wingman_node_t fleet[2] = {
            { 11U, ROLE_SEAD_SUPPRESSION, 80U, 90U, 950U, 992U },
            { 12U, ROLE_SEAD_SUPPRESSION, 75U, 50U, 900U, 990U }
        };
        uint32_t t0 = time_us_32();
        mission_cycle_result_t res = kaan_rtos_execute_dual_bus_cycle(
            bus_words, 3U, (uint32_t)a429, &ci, ROLE_SEAD_SUPPRESSION, fleet, 2U
        );
        if (rcs_m > 250U) {
            res.approved = false;
            res.status = MISSION_REJECT_CORE;
        }
        int fdr_rc = rtos_fdr_append_sealed(&g_fdr_ring, &res, (uint32_t)g_fdr_ring.count + 1U);
        uint32_t wcet_us = time_us_32() - t0;
        bool final_ok = (res.approved && fdr_rc == FDR_AUDIT_OK);
        set_hardware_interlock(final_ok);
        printf("RESULT approved=%d status=%d wcet_us=%lu fdr_rc=%d slot=%u gpio=%d\n",
               final_ok ? 1 : 0, (int)res.status, (unsigned long)wcet_us,
               fdr_rc, (unsigned int)g_fdr_ring.count, final_ok ? 1 : 0);
        return;
    }
    set_hardware_interlock(false);
    printf("ERR_FAIL_CLOSED unknown_cmd\n");
}

int main(void) {
    char buf[LINE_BUF_SIZE];
    size_t pos = 0U;

    stdio_init_all();
    gpio_init(INTERLOCK_GPIO_PIN);
    gpio_set_dir(INTERLOCK_GPIO_PIN, GPIO_OUT);
    set_hardware_interlock(false);

    rtos_fdr_init(&g_fdr_ring, 0x4B41414E5F46494EULL);

    while (true) {
        int ch = getchar_timeout_us(10000);
        if (ch == PICO_ERROR_TIMEOUT) {
            continue;
        }
        if (ch == '\r' || ch == '\n') {
            if (pos > 0U) {
                buf[pos] = '\0';
                handle_command(buf);
                pos = 0U;
            }
        } else if (pos + 1U < LINE_BUF_SIZE) {
            buf[pos++] = (char)ch;
        } else {
            pos = 0U;
            set_hardware_interlock(false);
        }
    }
    return 0;
}
