from dataclasses import dataclass
from kaan_core_ext_bridge import (
    NativeFdrRing,
    eval_havset_auto,
    native_available,
    select_wingman_auto,
)
from kaan_havset_bridge import HavsetRcsInput, HavsetRcsResult
from kaan_swarm_failover_bridge import FailoverDecision, SwarmNodeState


@dataclass(frozen=True)
class WingmanSortieStep:
    native_dll: bool
    rcs: HavsetRcsResult
    dispatch: FailoverDecision
    fdr_seq: int
    mission_approved: bool


class KizilelmaCoordinator:
    def __init__(self) -> None:
        self.ring = NativeFdrRing()

    def step(
        self,
        rcs_in: HavsetRcsInput,
        kizilelma: SwarmNodeState,
        anka_backup: SwarmNodeState,
    ) -> WingmanSortieStep:
        rcs_res = eval_havset_auto(rcs_in)
        self.ring.push_result(rcs_res, rcs_in.band)
        latest = self.ring.latest()
        seq = latest.seq if latest is not None else 0
        dec = select_wingman_auto(kizilelma, anka_backup)
        ok = bool(rcs_res.approved and dec.approved)
        return WingmanSortieStep(
            native_dll=native_available(),
            rcs=rcs_res,
            dispatch=dec,
            fdr_seq=seq,
            mission_approved=ok,
        )
