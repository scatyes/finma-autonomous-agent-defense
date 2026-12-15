from dataclasses import dataclass
from kaan_core_ext_bridge import eval_havset_auto, select_wingman_auto
from kaan_fdr_bridge import FdrRingBuffer
from kaan_havset_bridge import HavsetRcsInput
from kaan_swarm_failover_bridge import SwarmNodeState

@dataclass(frozen=True)
class MissionStepOutcome:
    step_seq: int
    rcs_milli: int
    rcs_approved: bool
    assigned_callsign: str
    failover_used: bool
    gate_approved: bool
    reason_code: int

def run_mission_step(
    rcs_in: HavsetRcsInput,
    primary: SwarmNodeState,
    backup: SwarmNodeState,
    fdr: FdrRingBuffer,
) -> MissionStepOutcome:
    rcs_res = eval_havset_auto(rcs_in)
    rec = fdr.push_result(rcs_res, rcs_in.band)
    if not rcs_res.approved:
        return MissionStepOutcome(
            rec.seq,
            rcs_res.effective_rcs_milli,
            False,
            "NONE",
            False,
            False,
            rcs_res.reason_code,
        )
    dec = select_wingman_auto(primary, backup)
    return MissionStepOutcome(
        rec.seq,
        rcs_res.effective_rcs_milli,
        True,
        dec.selected_callsign,
        dec.failover_used,
        dec.approved,
        dec.reason_code,
    )

def run_batch(
    samples_milli: list[int],
    primary_ew_milli: int,
    backup_ew_milli: int = 700,
) -> tuple[list[MissionStepOutcome], FdrRingBuffer]:
    fdr = FdrRingBuffer()
    primary = SwarmNodeState(1, "KIZILELMA-01", 992, 12, primary_ew_milli, 55)
    backup = SwarmNodeState(2, "ANKA-3-02", 990, 14, backup_ew_milli, 60)
    outcomes: list[MissionStepOutcome] = []
    for sample in samples_milli:
        rcs_in = HavsetRcsInput(0, 0, sample, 0, 12, 992, 0)
        outcomes.append(run_mission_step(rcs_in, primary, backup, fdr))
    return outcomes, fdr
