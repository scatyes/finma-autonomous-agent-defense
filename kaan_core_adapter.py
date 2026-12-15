import hashlib
import hmac
from dataclasses import dataclass
from typing import Any, Mapping
from kaan_core_skeleton import CoreDecision, CoreFrame, kaan_core_step
from kaan_rcs_budget_bridge import RcsBudgetSample

STAGES = (
    (0x01, "BUS"),
    (0x02, "FINMA"),
    (0x04, "SENSOR_HMD"),
    (0x08, "IWB"),
    (0x10, "RCS"),
)

@dataclass(frozen=True)
class SealedCoreTrace:
    decision: CoreDecision
    passed_stages: tuple[str, ...]
    canonical_payload: str
    hmac_sha256: str

def frame_from_mapping(data: Mapping[str, Any]) -> CoreFrame:
    rcs = RcsBudgetSample(
        aspect_mdeg=int(data["aspect_mdeg"]),
        band=int(data["band"]),
        base_rcs_milli=int(data.get("base_rcs_milli", 100)),
        bay_delta_milli=int(data["bay_delta_milli"]),
        emitter_leak_milli=int(data.get("emitter_leak_milli", 0)),
        risk_milli=int(data["risk_milli"]),
        confidence_milli=int(data["confidence_milli"]),
        emcon_active=bool(data.get("emcon_active", True)),
    )
    return CoreFrame(
        raw_bus_word=int(data["raw_bus_word"]),
        parity_ok=bool(data["parity_ok"]),
        confidence_milli=int(data["confidence_milli"]),
        risk_milli=int(data["risk_milli"]),
        sensor_div_mdeg=int(data["sensor_div_mdeg"]),
        door_ms=int(data["door_ms"]),
        rcs=rcs,
    )

def evaluate_and_seal(data: Mapping[str, Any], key: bytes) -> SealedCoreTrace:
    frame = frame_from_mapping(data)
    decision = kaan_core_step(frame)
    passed = tuple(name for bit, name in STAGES if decision.stage_mask & bit)
    payload = (
        f"word=0x{frame.raw_bus_word:04X}|conf={frame.confidence_milli}|"
        f"risk={frame.risk_milli}|mask=0x{decision.stage_mask:02X}|"
        f"status={decision.status}|approved={int(decision.approved)}"
    )
    digest = hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return SealedCoreTrace(decision, passed, payload, digest)
