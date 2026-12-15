import ctypes
import os

IWB_TAU_RISK_MILLI = 19
IWB_MIN_TRUST_MILLI = 985
IWB_MAX_DOOR_OPEN_MS = 1800
IWB_MAX_RCS_DELTA_MILLI = 250
IWB_OK = 0
IWB_ERR_EMPTY = -2
IWB_ERR_NO_LOCK = -3
IWB_ERR_RISK_GATE = -4
IWB_ERR_RCS_BUDGET = -5
WPN_GOKDOGAN = 1
WPN_BOZDOGAN = 2
WPN_GOKHAN = 3
WPN_SOM_J = 4

class IwbCmdC(ctypes.Structure):
    _fields_ = [
        ("bay_id", ctypes.c_uint8),
        ("weapon", ctypes.c_int),
        ("loaded", ctypes.c_bool),
        ("target_locked", ctypes.c_bool),
        ("trust_milli", ctypes.c_uint16),
        ("risk_milli", ctypes.c_uint16),
        ("door_open_ms", ctypes.c_uint16),
        ("rcs_delta_milli", ctypes.c_uint16),
    ]

class IwbDecisionC(ctypes.Structure):
    _fields_ = [
        ("open_door", ctypes.c_bool),
        ("release_weapon", ctypes.c_bool),
        ("bay_id", ctypes.c_uint8),
        ("weapon", ctypes.c_int),
        ("door_open_ms", ctypes.c_uint16),
        ("finma_approved", ctypes.c_bool),
        ("status_code", ctypes.c_int32),
    ]

class KaanIwbBridge:
    def __init__(self, dll_path="kaan_iwb_gate.dll"):
        self.lib = None
        p = os.path.abspath(dll_path)
        if os.path.exists(p):
            try:
                lib = ctypes.CDLL(p)
                lib.evaluate_iwb_release.argtypes = [
                    ctypes.POINTER(IwbCmdC),
                    ctypes.POINTER(IwbDecisionC),
                ]
                lib.evaluate_iwb_release.restype = ctypes.c_int
                self.lib = lib
            except (OSError, AttributeError):
                self.lib = None

    def backend_mode(self):
        return "NATIVE_C_CTYPES" if self.lib else "PYTHON_SIL_FALLBACK"

    def _deny(self, cmd, rc):
        return {
            "rc": rc,
            "open_door": False,
            "release_weapon": False,
            "bay_id": cmd["bay_id"],
            "weapon": cmd["weapon"],
            "door_open_ms": 0,
            "finma_approved": False,
            "backend": self.backend_mode(),
        }

    def evaluate(self, cmd):
        if self.lib:
            c = IwbCmdC(**cmd)
            d = IwbDecisionC()
            fn = self.lib.evaluate_iwb_release
            rc = fn(ctypes.byref(c), ctypes.byref(d))
            return {
                "rc": rc,
                "open_door": bool(d.open_door),
                "release_weapon": bool(d.release_weapon),
                "bay_id": d.bay_id,
                "weapon": d.weapon,
                "door_open_ms": d.door_open_ms,
                "finma_approved": bool(d.finma_approved),
                "backend": self.backend_mode(),
            }
        if not cmd["loaded"]:
            return self._deny(cmd, IWB_ERR_EMPTY)
        if not cmd["target_locked"]:
            return self._deny(cmd, IWB_ERR_NO_LOCK)
        if cmd["trust_milli"] < IWB_MIN_TRUST_MILLI:
            return self._deny(cmd, IWB_ERR_RISK_GATE)
        if cmd["risk_milli"] > IWB_TAU_RISK_MILLI:
            return self._deny(cmd, IWB_ERR_RISK_GATE)
        if cmd["door_open_ms"] <= 0:
            return self._deny(cmd, IWB_ERR_RCS_BUDGET)
        if cmd["door_open_ms"] > IWB_MAX_DOOR_OPEN_MS:
            return self._deny(cmd, IWB_ERR_RCS_BUDGET)
        if cmd["rcs_delta_milli"] > IWB_MAX_RCS_DELTA_MILLI:
            return self._deny(cmd, IWB_ERR_RCS_BUDGET)
        return {
            "rc": IWB_OK,
            "open_door": True,
            "release_weapon": True,
            "bay_id": cmd["bay_id"],
            "weapon": cmd["weapon"],
            "door_open_ms": cmd["door_open_ms"],
            "finma_approved": True,
            "backend": self.backend_mode(),
        }