/*
 * KAAN x FINMA Core v5.3 - Zero-Heap RTOS Wingman Swarm Consensus Engine
 * Deterministic Fixed-Point Arithmetic (No Dynamic Memory, No Floating Point)
 * Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
 */

#include "wingman_swarm_rtos.h"

static uint16_t evaluate_wingman_risk_milli(const rtos_wingman_node_t *unit) {
    if (unit->trust_milli < SWARM_MIN_TRUST_MILLI) {
        return 980U; /* Spoofed or compromised wingman agent */
    }
    if (unit->link_milli < SWARM_MIN_LINK_MILLI) {
        return 520U; /* Severe EW jamming / degraded datalink */
    }
    if (unit->fuel_pct < SWARM_MIN_FUEL_PCT) {
        return 350U; /* Critical fuel state */
    }
    return (uint16_t)(1000U - unit->trust_milli);
}

int rtos_assign_swarm_task(
    wingman_role_t required_role,
    const rtos_wingman_node_t *fleet,
    size_t fleet_count,
    rtos_swarm_order_t *out_order
) {
    size_t i;
    size_t limit;
    bool found = false;
    uint32_t best_utility = 0U;
    uint8_t best_id = 0U;
    uint16_t best_risk = 1000U;

    if (fleet == NULL || out_order == NULL) {
        return SWARM_ERR_NULL_PTR;
    }
    if (fleet_count == 0U) {
        out_order->assigned_unit_id = 0U;
        out_order->risk_milli = 1000U;
        out_order->utility_score = 0U;
        out_order->finma_approved = false;
        out_order->status_code = SWARM_ERR_EMPTY_FLEET;
        return SWARM_ERR_EMPTY_FLEET;
    }

    limit = (fleet_count > SWARM_MAX_UNITS) ? SWARM_MAX_UNITS : fleet_count;

    for (i = 0U; i < limit; i++) {
        uint16_t risk = evaluate_wingman_risk_milli(&fleet[i]);
        uint32_t role_bonus;
        uint32_t utility;

        if (risk > SWARM_TAU_RISK_MILLI) {
            continue;
        }

        role_bonus = (fleet[i].role == required_role) ? 250U : 0U;
        utility = ((uint32_t)fleet[i].fuel_pct * 4U) +
                  ((uint32_t)fleet[i].ammo_pct * 4U) +
                  (((uint32_t)fleet[i].link_milli * 200U) / 1000U) +
                  role_bonus;

        if (!found || utility > best_utility) {
            found = true;
            best_utility = utility;
            best_id = fleet[i].unit_id;
            best_risk = risk;
        }
    }

    if (!found) {
        out_order->assigned_unit_id = 0U;
        out_order->risk_milli = 990U;
        out_order->utility_score = 0U;
        out_order->finma_approved = false;
        out_order->status_code = SWARM_ERR_NO_TRUSTED_UNIT;
        return SWARM_ERR_NO_TRUSTED_UNIT;
    }

    out_order->assigned_unit_id = best_id;
    out_order->risk_milli = best_risk;
    out_order->utility_score = best_utility;
    out_order->finma_approved = true;
    out_order->status_code = SWARM_OK;
    return SWARM_OK;
}