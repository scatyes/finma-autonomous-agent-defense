#include "kaan_swarm_failover.h"

static uint8_t check_node(const kaan_swarm_node_t *n) {
    if (n->conf_milli < SWARM_MIN_CONF_MILLI) { return 1U; }
    if (n->risk_milli > SWARM_MAX_RISK_MILLI) { return 2U; }
    if (n->ew_link_milli < SWARM_MIN_LINK_MILLI) { return 3U; }
    if (n->fuel_pct < SWARM_MIN_FUEL_PCT) { return 4U; }
    return 0U;
}

int kaan_swarm_select_node(
    const kaan_swarm_node_t *primary,
    const kaan_swarm_node_t *backup,
    kaan_failover_decision_t *out
) {
    uint8_t p_err;
    uint8_t b_err;
    if ((primary == 0) || (backup == 0) || (out == 0)) { return -1; }
    out->selected_node_id = 0U;
    out->failover_used = 0U;
    out->approved = 0U;
    out->reason_code = 0U;
    p_err = check_node(primary);
    if (p_err == 0U) {
        out->selected_node_id = primary->node_id;
        out->approved = 1U;
        return 0;
    }
    b_err = check_node(backup);
    if (b_err == 0U) {
        out->selected_node_id = backup->node_id;
        out->failover_used = 1U;
        out->approved = 1U;
        out->reason_code = p_err;
        return 0;
    }
    out->reason_code = b_err;
    return 0;
}
