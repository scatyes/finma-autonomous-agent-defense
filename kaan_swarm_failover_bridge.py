from dataclasses import dataclass
from kaan_fdr_bridge import FdrRingBuffer
from kaan_havset_bridge import HavsetRcsResult

SWARM_MIN_CONF_MILLI = 985
SWARM_MAX_RISK_MILLI = 19
SWARM_MIN_LINK_MILLI = 400
SWARM_MIN_FUEL_PCT = 15

@dataclass(frozen=True)
class SwarmNodeState:
    node_id: int
    callsign: str
    conf_milli: int
    risk_milli: int
    ew_link_milli: int
    fuel_pct: int

@dataclass(frozen=True)
class FailoverDecision:
    selected_node_id: int
    selected_callsign: str
    failover_used: bool
    approved: bool
    reason_code: int

def _check_node(node: SwarmNodeState) -> int:
    if node.conf_milli < SWARM_MIN_CONF_MILLI:
        return 1
    if node.risk_milli > SWARM_MAX_RISK_MILLI:
        return 2
    if node.ew_link_milli < SWARM_MIN_LINK_MILLI:
        return 3
    if node.fuel_pct < SWARM_MIN_FUEL_PCT:
        return 4
    return 0

def select_wingman_node(
    primary: SwarmNodeState,
    backup: SwarmNodeState,
    fdr: FdrRingBuffer | None = None,
    rcs_milli: int = 0,
    band: int = 0,
) -> FailoverDecision:
    p_err = _check_node(primary)
    if p_err == 0:
        dec = FailoverDecision(primary.node_id, primary.callsign, False, True, 0)
    else:
        b_err = _check_node(backup)
        if b_err == 0:
            dec = FailoverDecision(backup.node_id, backup.callsign, True, True, p_err)
        else:
            dec = FailoverDecision(0, "NONE", False, False, b_err)
    if fdr is not None:
        fdr.push_result(HavsetRcsResult(rcs_milli, dec.approved, dec.reason_code), band)
    return dec
