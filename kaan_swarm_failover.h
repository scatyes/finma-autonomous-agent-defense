#ifndef KAAN_SWARM_FAILOVER_H
#define KAAN_SWARM_FAILOVER_H

#include <stdint.h>

#define SWARM_MIN_CONF_MILLI 985U
#define SWARM_MAX_RISK_MILLI 19U
#define SWARM_MIN_LINK_MILLI 400U
#define SWARM_MIN_FUEL_PCT   15U

typedef struct {
    uint8_t  node_id;
    uint32_t conf_milli;
    uint32_t risk_milli;
    uint32_t ew_link_milli;
    uint32_t fuel_pct;
} kaan_swarm_node_t;

typedef struct {
    uint8_t selected_node_id;
    uint8_t failover_used;
    uint8_t approved;
    uint8_t reason_code;
} kaan_failover_decision_t;

int kaan_swarm_select_node(
    const kaan_swarm_node_t *primary,
    const kaan_swarm_node_t *backup,
    kaan_failover_decision_t *out
);

#endif
