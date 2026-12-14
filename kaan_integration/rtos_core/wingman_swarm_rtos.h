/*
 * KAAN x FINMA Core v5.3 - Zero-Heap RTOS Wingman Swarm Consensus Engine
 * MISRA-C / ARINC 653 Partition Compliant (0-Heap, Bounded WCET)
 * Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 */

#ifndef WINGMAN_SWARM_RTOS_H
#define WINGMAN_SWARM_RTOS_H

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

#define SWARM_MAX_UNITS             8U
#define SWARM_TAU_RISK_MILLI        19U     /* T = 0.019 deterministic gate */
#define SWARM_MIN_TRUST_MILLI       985U    /* >= 0.985 trust score required */
#define SWARM_MIN_LINK_MILLI        400U    /* >= 0.400 EW link health required */
#define SWARM_MIN_FUEL_PCT          15U     /* >= 15% fuel reserve required */

#define SWARM_OK                    0
#define SWARM_ERR_NULL_PTR          -1
#define SWARM_ERR_EMPTY_FLEET       -2
#define SWARM_ERR_NO_TRUSTED_UNIT   -3

typedef enum {
    ROLE_SEAD_SUPPRESSION = 1,
    ROLE_ISR_RECON        = 2,
    ROLE_AEW_ESCORT       = 3,
    ROLE_STRIKE           = 4
} wingman_role_t;

typedef struct {
    uint8_t        unit_id;
    wingman_role_t role;
    uint8_t        fuel_pct;       /* [0..100] */
    uint8_t        ammo_pct;       /* [0..100] */
    uint16_t       link_milli;     /* [0..1000] */
    uint16_t       trust_milli;    /* [0..1000] */
} rtos_wingman_node_t;

typedef struct {
    uint8_t  assigned_unit_id;
    uint16_t risk_milli;
    uint32_t utility_score;
    bool     finma_approved;
    int32_t  status_code;
} rtos_swarm_order_t;

int rtos_assign_swarm_task(
    wingman_role_t required_role,
    const rtos_wingman_node_t *fleet,
    size_t fleet_count,
    rtos_swarm_order_t *out_order
);

#ifdef __cplusplus
}
#endif

#endif /* WINGMAN_SWARM_RTOS_H */