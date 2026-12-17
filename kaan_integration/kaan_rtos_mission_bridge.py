import ctypes, os, subprocess, sys, tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence

ROOT_DIR = Path(__file__).resolve().parent.parent
RTOS_DIR = Path(__file__).resolve().parent / "rtos_core"
_LIB_CACHE: Optional[Path] = None

def build_arinc429_word(label: int, data: int, ssm: int = 3, valid_parity: bool = True) -> int:
    word = (label & 0xFF) | ((data & 0x1FFFFF) << 8) | ((ssm & 0x3) << 29)
    ones = bin(word).count("1")
    parity = 1 if (ones % 2 == 0) else 0
    if not valid_parity:
        parity ^= 1
    return word | (parity << 31)

class RcsBudgetSampleC(ctypes.Structure):
    _fields_ = [("aspect_mdeg", ctypes.c_int32), ("band", ctypes.c_int), ("base_rcs_milli", ctypes.c_uint16), ("bay_delta_milli", ctypes.c_uint16), ("emitter_leak_milli", ctypes.c_uint16), ("risk_milli", ctypes.c_uint16), ("confidence_milli", ctypes.c_uint16), ("emcon_active", ctypes.c_uint8)]

class CoreFrameC(ctypes.Structure):
    _fields_ = [("raw_bus_word", ctypes.c_uint16), ("parity_ok", ctypes.c_uint8), ("confidence_milli", ctypes.c_uint16), ("risk_milli", ctypes.c_uint16), ("sensor_div_mdeg", ctypes.c_uint16), ("door_ms", ctypes.c_uint16), ("rcs", RcsBudgetSampleC)]

class UnifiedCycleInputC(ctypes.Structure):
    _fields_ = [("core_frame", CoreFrameC), ("flight_mode", ctypes.c_int), ("target_partition", ctypes.c_int), ("write_request", ctypes.c_bool), ("datalink_lost", ctypes.c_bool), ("ast_signature_clean", ctypes.c_bool)]

class UnifiedCycleOutputC(ctypes.Structure):
    _fields_ = [("approved", ctypes.c_bool), ("stage_mask", ctypes.c_uint8), ("core_status", ctypes.c_int), ("routed_partition", ctypes.c_int), ("action_code", ctypes.c_uint16)]

class RtosWingmanNodeC(ctypes.Structure):
    _fields_ = [("unit_id", ctypes.c_uint8), ("role", ctypes.c_int), ("fuel_pct", ctypes.c_uint8), ("ammo_pct", ctypes.c_uint8), ("link_milli", ctypes.c_uint16), ("trust_milli", ctypes.c_uint16)]

class RtosSwarmOrderC(ctypes.Structure):
    _fields_ = [("assigned_unit_id", ctypes.c_uint8), ("risk_milli", ctypes.c_uint16), ("utility_score", ctypes.c_uint32), ("finma_approved", ctypes.c_bool), ("status_code", ctypes.c_int32)]

class MissionCycleResultC(ctypes.Structure):
    _fields_ = [("status", ctypes.c_int), ("approved", ctypes.c_bool), ("bus_rc", ctypes.c_int), ("arinc429_rc", ctypes.c_int), ("core_out", UnifiedCycleOutputC), ("swarm_order", RtosSwarmOrderC)]

@dataclass(frozen=True)
class MissionCycleVerdict:
    status: int; approved: bool; bus_rc: int; arinc429_rc: int; stage_mask: int; core_status: int; routed_partition: int; action_code: int; assigned_unit_id: int; swarm_risk_milli: int; swarm_utility_score: int; swarm_approved: bool
    fdr_record_rc: int = 0
    fdr_verify_rc: int = 0

class KaanRtosMissionBridge:
    def __init__(self, lib_path: Optional[Path] = None, audit_key: int = 0x4B41414E) -> None:
        self._lib_path = lib_path or self._compile_shared_lib()
        self._lib = ctypes.CDLL(str(self._lib_path))
        self._fn_dual = self._lib.kaan_rtos_execute_dual_bus_cycle
        self._fn_dual.argtypes = [ctypes.POINTER(ctypes.c_uint16), ctypes.c_size_t, ctypes.c_uint32, ctypes.POINTER(UnifiedCycleInputC), ctypes.c_int, ctypes.POINTER(RtosWingmanNodeC), ctypes.c_size_t]
        self._fn_dual.restype = MissionCycleResultC
        self._fn_bb_init = self._lib.kaan_rtos_blackbox_init
        self._fn_bb_init.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self._fn_bb_init.restype = ctypes.c_int
        self._fn_bb_rec = self._lib.kaan_rtos_blackbox_record_cycle
        self._fn_bb_rec.argtypes = [ctypes.c_void_p, ctypes.POINTER(UnifiedCycleInputC), ctypes.POINTER(MissionCycleResultC)]
        self._fn_bb_rec.restype = ctypes.c_int
        self._fn_bb_ver = self._lib.kaan_rtos_blackbox_verify_last
        self._fn_bb_ver.argtypes = [ctypes.c_void_p]
        self._fn_bb_ver.restype = ctypes.c_int
        self._bb_buf = ctypes.create_string_buffer(8192)
        self._fn_bb_init(self._bb_buf, ctypes.c_uint32(int(audit_key) & 0xFFFFFFFF))

    def _compile_shared_lib(self) -> Path:
        global _LIB_CACHE
        if _LIB_CACHE is not None and _LIB_CACHE.exists():
            return _LIB_CACHE
        ext = ".dll" if os.name == "nt" else ".so"
        out_dir = Path(tempfile.gettempdir()) / "kaan_rtos_bridge_fdr"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_lib = out_dir / f"libkaan_rtos_fdr_{os.getpid()}{ext}"
        sources = [
            str(ROOT_DIR / "kaan_core_skeleton.c"),
            str(ROOT_DIR / "kaan_rcs_budget.c"),
            str(ROOT_DIR / "kaan_fdr_ring.c"),
            str(ROOT_DIR / "kaan_hmac_seal.c"),
            str(RTOS_DIR / "avionics_bus_decoder.c"),
            str(RTOS_DIR / "kaan_rtos_unified.c"),
            str(RTOS_DIR / "wingman_swarm_rtos.c"),
            str(RTOS_DIR / "kaan_rtos_mission_loop.c"),
            str(RTOS_DIR / "kaan_rtos_fdr_audit.c"),
        ]
        cmd = ["gcc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-shared"]
        if os.name != "nt":
            cmd.append("-fPIC")
        cmd.extend([f"-I{ROOT_DIR}", f"-I{RTOS_DIR}", *sources, "-o", str(out_lib)])
        subprocess.run(cmd, check=True)
        _LIB_CACHE = out_lib
        return out_lib

    def execute_cycle(self, bus_words: Sequence[int], core_input: UnifiedCycleInputC, required_role: int, fleet: Sequence[RtosWingmanNodeC], arinc429_word: Optional[int] = None) -> MissionCycleVerdict:
        a429 = build_arinc429_word(0x01, 0x123, 3, True) if arinc429_word is None else int(arinc429_word)
        bus_arr = (ctypes.c_uint16 * len(bus_words))(*bus_words)
        fleet_arr = (RtosWingmanNodeC * len(fleet))(*fleet)
        res: MissionCycleResultC = self._fn_dual(bus_arr, len(bus_words), ctypes.c_uint32(a429), ctypes.byref(core_input), int(required_role), fleet_arr, len(fleet))
        rec_rc = int(self._fn_bb_rec(self._bb_buf, ctypes.byref(core_input), ctypes.byref(res)))
        ver_rc = int(self._fn_bb_ver(self._bb_buf))
        return MissionCycleVerdict(int(res.status), bool(res.approved), int(res.bus_rc), int(res.arinc429_rc), int(res.core_out.stage_mask), int(res.core_out.core_status), int(res.core_out.routed_partition), int(res.core_out.action_code), int(res.swarm_order.assigned_unit_id), int(res.swarm_order.risk_milli), int(res.swarm_order.utility_score), bool(res.swarm_order.finma_approved), rec_rc, ver_rc)

    def verify_fdr_seal(self) -> int:
        return int(self._fn_bb_ver(self._bb_buf))

    def inject_fdr_tamper(self, byte_offset: int = 8) -> None:
        raw = bytearray(self._bb_buf.raw)
        raw[byte_offset] ^= 0xFF
        self._bb_buf.raw = bytes(raw)
