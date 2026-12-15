from dataclasses import dataclass
from kaan_core_ext_bridge import (
    NativeFdrRing,
    eval_havset_auto,
    native_available,
    select_wingman_auto,
)
from kaan_havset_bridge import HavsetRcsInput, HavsetRcsResult
from kaan_swarm_failover_bridge import FailoverDecision, SwarmNodeState

STAGE_BUS = 0x01
STAGE_FINMA = 0x02
STAGE_SENSOR_HMD = 0x04
STAGE_IWB = 0x08
STAGE_RCS = 0x10
STAGE_MASK_ALL = 0x1F


@dataclass(frozen=True)
class WingmanSortieStep:
    native_dll: bool
    rcs: HavsetRcsResult
    dispatch: FailoverDecision
    fdr_seq: int
    stage_mask: int
    mission_approved: bool


class KizilelmaCoordinator:
    def __init__(self) -> None:
        self.ring = NativeFdrRing()

    def step(
        self,
        rcs_in: HavsetRcsInput,
        kizilelma: SwarmNodeState,
        anka_backup: SwarmNodeState,
        bus_ok: bool = True,
        sensor_hmd_ok: bool = True,
        iwb_ok: bool = True,
    ) -> WingmanSortieStep:
        rcs_res = eval_havset_auto(rcs_in)
        self.ring.push_result(rcs_res, rcs_in.band)
        latest = self.ring.latest()
        seq = latest.seq if latest is not None else 0
        dec = select_wingman_auto(kizilelma, anka_backup)
        mask = 0
        if bus_ok:
            mask |= STAGE_BUS
        if rcs_in.risk_milli <= 19 and rcs_in.conf_milli >= 985:
            mask |= STAGE_FINMA
        if sensor_hmd_ok:
            mask |= STAGE_SENSOR_HMD
        if iwb_ok:
            mask |= STAGE_IWB
        if rcs_res.approved:
            mask |= STAGE_RCS
        ok = bool((mask == STAGE_MASK_ALL) and dec.approved)
        return WingmanSortieStep(
            native_dll=native_available(),
            rcs=rcs_res,
            dispatch=dec,
            fdr_seq=seq,
            stage_mask=mask,
            mission_approved=ok,
        )
