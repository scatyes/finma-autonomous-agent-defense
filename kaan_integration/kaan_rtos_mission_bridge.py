"""Proprietary & Confidential - Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
Turkish Defense Industry Endowment (SSB, TUSAS, ASELSAN, ROKETSAN, HAVELSAN, TUBITAK BILGEM).
C/Python ctypes Bridge for End-to-End RTOS Mission Loop (1553B -> Unified Core -> Wingman Swarm).
"""
from __future__ import annotations

import ctypes
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence

ROOT_DIR = Path(__file__).resolve().parent.parent
RTOS_DIR = ROOT_DIR / "kaan_integration" / "rtos_core"


class RcsBudgetSampleC(ctypes.Structure):
    _fields_ = [
        ("aspect_mdeg", ctypes.c_int32),
        ("band", ctypes.c_int),
        ("base_rcs_milli", ctypes.c_uint16),
        ("bay_delta_milli", ctypes.c_uint16),
        ("emitter_leak_milli", ctypes.c_uint16),
        ("risk_milli", ctypes.c_uint16),
        ("confidence_milli", ctypes.c_uint16),
        ("emcon_active", ctypes.c_uint8),
    ]


class CoreFrameC(ctypes.Structure):
    _fields_ = [
        ("raw_bus_word", ctypes.c_uint16),
        ("parity_ok", ctypes.c_uint8),
        ("confidence_milli", ctypes.c_uint16),
        ("risk_milli", ctypes.c_uint16),
        ("sensor_div_mdeg", ctypes.c_uint16),
        ("door_ms", ctypes.c_uint16),
        ("rcs", RcsBudgetSampleC),
    ]


class UnifiedCycleInputC(ctypes.Structure):
    _fields_ = [
        ("core_frame", CoreFrameC),
        ("flight_mode", ctypes.c_int),
        ("target_partition", ctypes.c_int),
        ("write_request", ctypes.c_bool),
        ("datalink_lost", ctypes.c_bool),
        ("ast_signature_clean", ctypes.c_bool),
    ]


class UnifiedCycleOutputC(ctypes.Structure):
    _fields_ = [
        ("approved", ctypes.c_bool),
        ("stage_mask", ctypes.c_uint8),
        ("core_status", ctypes.c_int),
        ("routed_partition", ctypes.c_int),
        ("action_code", ctypes.c_uint16),
    ]


class RtosWingmanNodeC(ctypes.Structure):
    _fields_ = [
        ("unit_id", ctypes.c_uint8),
        ("role", ctypes.c_int),
        ("fuel_pct", ctypes.c_uint8),
        ("ammo_pct", ctypes.c_uint8),
        ("link_milli", ctypes.c_uint16),
        ("trust_milli", ctypes.c_uint16),
    ]


class RtosSwarmOrderC(ctypes.Structure):
    _fields_ = [
        ("assigned_unit_id", ctypes.c_uint8),
        ("risk_milli", ctypes.c_uint16),
        ("utility_score", ctypes.c_uint32),
        ("finma_approved", ctypes.c_bool),
        ("status_code", ctypes.c_int32),
    ]


class MissionCycleResultC(ctypes.Structure):
    _fields_ = [
        ("status", ctypes.c_int),
        ("approved", ctypes.c_bool),
        ("bus_rc", ctypes.c_int),
        ("core_out", UnifiedCycleOutputC),
        ("swarm_order", RtosSwarmOrderC),
    ]


@dataclass(frozen=True)
class MissionCycleVerdict:
    status: int
    approved: bool
    bus_rc: int
    stage_mask: int
    core_status: int
    routed_partition: int
    action_code: int
    assigned_unit_id: int
    swarm_risk_milli: int
    swarm_utility_score: int
    swarm_approved: bool


class KaanRtosMissionBridge:
    def __init__(self, lib_path: Optional[Path] = None) -> None:
        self._lib_path = lib_path or self._compile_shared_lib()
        self._lib = ctypes.CDLL(str(self._lib_path))
        self._fn = self._lib.kaan_rtos_execute_mission_cycle
        self._fn.argtypes = [
            ctypes.POINTER(ctypes.c_uint16),
            ctypes.c_size_t,
            ctypes.POINTER(UnifiedCycleInputC),
            ctypes.c_int,
            ctypes.POINTER(RtosWingmanNodeC),
            ctypes.c_size_t,
        ]
        self._fn.restype = MissionCycleResultC

    @staticmethod
    def _compile_shared_lib() -> Path:
        ext = ".dll" if os.name == "nt" else ".so"
        out_dir = Path(tempfile.gettempdir()) / "kaan_rtos_bridge_bin"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_lib = out_dir / f"kaan_rtos_mission{ext}"
        sources = [
            str(ROOT_DIR / "kaan_core_skeleton.c"),
            str(ROOT_DIR / "kaan_rcs_budget.c"),
            str(RTOS_DIR / "avionics_bus_decoder.c"),
            str(RTOS_DIR / "kaan_rtos_unified.c"),
            str(RTOS_DIR / "wingman_swarm_rtos.c"),
            str(RTOS_DIR / "kaan_rtos_mission_loop.c"),
        ]
        cmd = [
            "gcc",
            "-std=c11",
            "-O2",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-shared",
        ]
        if os.name != "nt":
            cmd.append("-fPIC")
        cmd.extend([f"-I{ROOT_DIR}", f"-I{RTOS_DIR}", *sources, "-o", str(out_lib)])
        subprocess.run(cmd, check=True)
        return out_lib

    def execute_cycle(
        self,
        bus_words: Sequence[int],
        core_input: UnifiedCycleInputC,
        required_role: int,
        fleet: Sequence[RtosWingmanNodeC],
    ) -> MissionCycleVerdict:
        bus_arr = (ctypes.c_uint16 * len(bus_words))(*bus_words)
        fleet_arr = (RtosWingmanNodeC * len(fleet))(*fleet)
        res: MissionCycleResultC = self._fn(
            bus_arr,
            len(bus_words),
            ctypes.byref(core_input),
            int(required_role),
            fleet_arr,
            len(fleet),
        )
        return MissionCycleVerdict(
            status=int(res.status),
            approved=bool(res.approved),
            bus_rc=int(res.bus_rc),
            stage_mask=int(res.core_out.stage_mask),
            core_status=int(res.core_out.core_status),
            routed_partition=int(res.core_out.routed_partition),
            action_code=int(res.core_out.action_code),
            assigned_unit_id=int(res.swarm_order.assigned_unit_id),
            swarm_risk_milli=int(res.swarm_order.risk_milli),
            swarm_utility_score=int(res.swarm_order.utility_score),
            swarm_approved=bool(res.swarm_order.finma_approved),
        )