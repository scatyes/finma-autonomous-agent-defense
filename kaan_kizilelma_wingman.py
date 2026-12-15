from dataclasses import dataclass
import json
from pathlib import Path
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

FNV1A_32_OFFSET = 0x811C9DC5
FNV1A_32_PRIME = 0x01000193


def fnv1a_32_hex(payload: str) -> str:
    h = FNV1A_32_OFFSET
    for b in payload.encode("utf-8"):
        h ^= b
        h = (h * FNV1A_32_PRIME) & 0xFFFFFFFF
    return f"{h:08X}"


def compute_step_seal(
    prev_seal: str,
    fdr_seq: int,
    effective_rcs_milli: int,
    stage_mask: int,
    selected_node_id: int,
    mission_approved: bool,
) -> str:
    raw = (
        f"{prev_seal}|{fdr_seq}|{effective_rcs_milli}|"
        f"{stage_mask:02X}|{selected_node_id}|{int(mission_approved)}"
    )
    return fnv1a_32_hex(raw)


@dataclass(frozen=True)
class WingmanSortieStep:
    native_dll: bool
    rcs: HavsetRcsResult
    dispatch: FailoverDecision
    fdr_seq: int
    stage_mask: int
    mission_approved: bool
    prev_seal: str
    seal_hex: str

    def to_dict(self) -> dict:
        return {
            "fdr_seq": self.fdr_seq,
            "effective_rcs_milli": self.rcs.effective_rcs_milli,
            "stage_mask": f"{self.stage_mask:02X}",
            "selected_node_id": self.dispatch.selected_node_id,
            "selected_callsign": self.dispatch.selected_callsign,
            "failover_used": self.dispatch.failover_used,
            "mission_approved": self.mission_approved,
            "prev_seal": self.prev_seal,
            "seal_hex": self.seal_hex,
        }


def verify_step_chain(steps: list[WingmanSortieStep]) -> bool:
    expected_prev = "00000000"
    for s in steps:
        if s.prev_seal != expected_prev:
            return False
        calc = compute_step_seal(
            s.prev_seal,
            s.fdr_seq,
            s.rcs.effective_rcs_milli,
            s.stage_mask,
            s.dispatch.selected_node_id,
            s.mission_approved,
        )
        if s.seal_hex != calc:
            return False
        expected_prev = s.seal_hex
    return True


def export_jsonl(steps: list[WingmanSortieStep], out_path: str | Path) -> Path:
    target = Path(out_path)
    lines = [json.dumps(s.to_dict(), separators=(",", ":")) for s in steps]
    body = ("\n".join(lines) + "\n") if lines else ""
    target.write_text(body, encoding="utf-8")
    return target


def verify_jsonl(log_path: str | Path) -> bool:
    target = Path(log_path)
    raw_lines = [ln for ln in target.read_text(encoding="utf-8").splitlines() if ln]
    expected_prev = "00000000"
    for ln in raw_lines:
        rec = json.loads(ln)
        if rec["prev_seal"] != expected_prev:
            return False
        mask_val = int(rec["stage_mask"], 16)
        calc = compute_step_seal(
            rec["prev_seal"],
            int(rec["fdr_seq"]),
            int(rec["effective_rcs_milli"]),
            mask_val,
            int(rec["selected_node_id"]),
            bool(rec["mission_approved"]),
        )
        if rec["seal_hex"] != calc:
            return False
        expected_prev = rec["seal_hex"]
    return True


class KizilelmaCoordinator:
    def __init__(self) -> None:
        self.ring = NativeFdrRing()
        self._last_seal = "00000000"

    def reset(self) -> None:
        self.ring = NativeFdrRing()
        self._last_seal = "00000000"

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
        prev = self._last_seal
        seal = compute_step_seal(
            prev,
            seq,
            rcs_res.effective_rcs_milli,
            mask,
            dec.selected_node_id,
            ok,
        )
        self._last_seal = seal
        return WingmanSortieStep(
            native_dll=native_available(),
            rcs=rcs_res,
            dispatch=dec,
            fdr_seq=seq,
            stage_mask=mask,
            mission_approved=ok,
            prev_seal=prev,
            seal_hex=seal,
        )
