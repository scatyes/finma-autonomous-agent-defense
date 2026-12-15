import ctypes
from pathlib import Path
from kaan_fdr_bridge import KAAN_FDR_CAPACITY, FdrRecord, FdrRingBuffer
from kaan_havset_bridge import HavsetRcsInput, HavsetRcsResult, eval_havset_rcs
from kaan_swarm_failover_bridge import (
    FailoverDecision,
    SwarmNodeState,
    select_wingman_node,
)


class CHavsetRcsInput(ctypes.Structure):
    _fields_ = [
        ("azimuth_mdeg", ctypes.c_int32),
        ("elevation_mdeg", ctypes.c_int32),
        ("base_rcs_milli", ctypes.c_uint32),
        ("iwb_delta_milli", ctypes.c_uint32),
        ("risk_milli", ctypes.c_uint32),
        ("conf_milli", ctypes.c_uint32),
        ("band", ctypes.c_uint8),
    ]


class CHavsetRcsResult(ctypes.Structure):
    _fields_ = [
        ("effective_rcs_milli", ctypes.c_uint32),
        ("approved", ctypes.c_uint8),
        ("reason_code", ctypes.c_uint8),
    ]


class CSwarmNode(ctypes.Structure):
    _fields_ = [
        ("node_id", ctypes.c_uint8),
        ("conf_milli", ctypes.c_uint32),
        ("risk_milli", ctypes.c_uint32),
        ("ew_link_milli", ctypes.c_uint32),
        ("fuel_pct", ctypes.c_uint32),
    ]


class CFailoverDecision(ctypes.Structure):
    _fields_ = [
        ("selected_node_id", ctypes.c_uint8),
        ("failover_used", ctypes.c_uint8),
        ("approved", ctypes.c_uint8),
        ("reason_code", ctypes.c_uint8),
    ]


class CFdrRecord(ctypes.Structure):
    _fields_ = [
        ("seq", ctypes.c_uint32),
        ("effective_rcs_milli", ctypes.c_uint32),
        ("approved", ctypes.c_uint8),
        ("reason_code", ctypes.c_uint8),
        ("band", ctypes.c_uint8),
        ("reserved", ctypes.c_uint8),
    ]


class CFdrRing(ctypes.Structure):
    _fields_ = [
        ("slots", CFdrRecord * KAAN_FDR_CAPACITY),
        ("head", ctypes.c_uint32),
        ("count", ctypes.c_uint32),
        ("next_seq", ctypes.c_uint32),
    ]


def _load_dll():
    dll_path = Path(__file__).resolve().parent / "kaan_core_ext.dll"
    if not dll_path.exists():
        return None
    lib = ctypes.CDLL(str(dll_path))
    lib.havset_eval_rcs.argtypes = [
        ctypes.POINTER(CHavsetRcsInput),
        ctypes.POINTER(CHavsetRcsResult),
    ]
    lib.havset_eval_rcs.restype = ctypes.c_int
    lib.kaan_swarm_select_node.argtypes = [
        ctypes.POINTER(CSwarmNode),
        ctypes.POINTER(CSwarmNode),
        ctypes.POINTER(CFailoverDecision),
    ]
    lib.kaan_swarm_select_node.restype = ctypes.c_int
    lib.kaan_fdr_init.argtypes = [ctypes.POINTER(CFdrRing)]
    lib.kaan_fdr_init.restype = ctypes.c_int
    lib.kaan_fdr_push.argtypes = [
        ctypes.POINTER(CFdrRing),
        ctypes.c_uint32,
        ctypes.c_uint8,
        ctypes.c_uint8,
        ctypes.c_uint8,
    ]
    lib.kaan_fdr_push.restype = ctypes.c_int
    lib.kaan_fdr_latest.argtypes = [
        ctypes.POINTER(CFdrRing),
        ctypes.POINTER(CFdrRecord),
    ]
    lib.kaan_fdr_latest.restype = ctypes.c_int
    return lib


_DLL = _load_dll()


def native_available() -> bool:
    return _DLL is not None


def eval_havset_auto(inp: HavsetRcsInput) -> HavsetRcsResult:
    if _DLL is None:
        return eval_havset_rcs(inp)
    cin = CHavsetRcsInput(
        inp.azimuth_mdeg,
        inp.elevation_mdeg,
        inp.base_rcs_milli,
        inp.iwb_delta_milli,
        inp.risk_milli,
        inp.conf_milli,
        inp.band,
    )
    cout = CHavsetRcsResult()
    rc = _DLL.havset_eval_rcs(ctypes.byref(cin), ctypes.byref(cout))
    if rc != 0:
        raise RuntimeError(f"havset_eval_rcs error: {rc}")
    return HavsetRcsResult(
        int(cout.effective_rcs_milli),
        bool(cout.approved),
        int(cout.reason_code),
    )


def select_wingman_auto(
    primary: SwarmNodeState,
    backup: SwarmNodeState,
) -> FailoverDecision:
    if _DLL is None:
        return select_wingman_node(primary, backup)
    cp = CSwarmNode(
        primary.node_id,
        primary.conf_milli,
        primary.risk_milli,
        primary.ew_link_milli,
        primary.fuel_pct,
    )
    cb = CSwarmNode(
        backup.node_id,
        backup.conf_milli,
        backup.risk_milli,
        backup.ew_link_milli,
        backup.fuel_pct,
    )
    cout = CFailoverDecision()
    rc = _DLL.kaan_swarm_select_node(
        ctypes.byref(cp),
        ctypes.byref(cb),
        ctypes.byref(cout),
    )
    if rc != 0:
        raise RuntimeError(f"kaan_swarm_select_node error: {rc}")
    names = {
        primary.node_id: primary.callsign,
        backup.node_id: backup.callsign,
    }
    sel_id = int(cout.selected_node_id)
    return FailoverDecision(
        sel_id,
        names.get(sel_id, "NONE"),
        bool(cout.failover_used),
        bool(cout.approved),
        int(cout.reason_code),
    )


class NativeFdrRing:
    def __init__(self) -> None:
        self._py = None if _DLL is not None else FdrRingBuffer()
        self._ring = CFdrRing()
        if _DLL is not None:
            rc = _DLL.kaan_fdr_init(ctypes.byref(self._ring))
            if rc != 0:
                raise RuntimeError(f"kaan_fdr_init error: {rc}")

    @property
    def count(self) -> int:
        if self._py is not None:
            return self._py.count
        return int(self._ring.count)

    def push_result(self, res: HavsetRcsResult, band: int = 0) -> None:
        if self._py is not None:
            self._py.push_result(res, band)
            return
        rc = _DLL.kaan_fdr_push(
            ctypes.byref(self._ring),
            int(res.effective_rcs_milli),
            1 if res.approved else 0,
            int(res.reason_code),
            int(band),
        )
        if rc != 0:
            raise RuntimeError(f"kaan_fdr_push error: {rc}")

    def latest(self) -> FdrRecord | None:
        if self._py is not None:
            return self._py.latest()
        out = CFdrRecord()
        rc = _DLL.kaan_fdr_latest(ctypes.byref(self._ring), ctypes.byref(out))
        if rc != 0:
            return None
        return FdrRecord(
            int(out.seq),
            int(out.effective_rcs_milli),
            bool(out.approved),
            int(out.reason_code),
            int(out.band),
        )
