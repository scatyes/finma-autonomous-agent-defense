import ctypes
import os

FUSION_TAU_RISK_MILLI = 19
FUSION_OK = 0
FUSION_ERR_NO_TRACK = -2
FUSION_ERR_SPOOF_RISK = -3

SENSOR_MURAD_AESA = 1
SENSOR_KARAT_IRST = 2
SENSOR_TOYGUN_EOTS = 3


class SensorObsC(ctypes.Structure):
    _fields_ = [
        ("kind", ctypes.c_int),
        ("valid", ctypes.c_bool),
        ("az_mdeg", ctypes.c_int32),
        ("el_mdeg", ctypes.c_int32),
        ("conf_milli", ctypes.c_uint16),
    ]


class FusedTrackC(ctypes.Structure):
    _fields_ = [
        ("fused_az_mdeg", ctypes.c_int32),
        ("fused_el_mdeg", ctypes.c_int32),
        ("trust_milli", ctypes.c_uint16),
        ("risk_milli", ctypes.c_uint16),
        ("active_sources", ctypes.c_uint8),
        ("passive_only", ctypes.c_bool),
        ("finma_approved", ctypes.c_bool),
        ("status_code", ctypes.c_int32),
    ]


class KaanSensorFusionBridge:
    def __init__(self, dll_path="kaan_sensor_fusion.dll"):
        self.dll_path = os.path.abspath(dll_path)
        self.lib = None
        if os.path.exists(self.dll_path):
            try:
                lib = ctypes.CDLL(self.dll_path)
                lib.fuse_kaan_sensors.argtypes = [
                    ctypes.c_bool,
                    ctypes.POINTER(SensorObsC),
                    ctypes.POINTER(SensorObsC),
                    ctypes.POINTER(SensorObsC),
                    ctypes.POINTER(FusedTrackC),
                ]
                lib.fuse_kaan_sensors.restype = ctypes.c_int
                self.lib = lib
            except (OSError, AttributeError):
                self.lib = None

    def backend_mode(self):
        return "NATIVE_C_CTYPES" if self.lib else "PYTHON_SIL_FALLBACK"

    def fuse(self, emcon_silent, murad, karat, toygun):
        if self.lib:
            m = SensorObsC(SENSOR_MURAD_AESA, **murad)
            k = SensorObsC(SENSOR_KARAT_IRST, **karat)
            t = SensorObsC(SENSOR_TOYGUN_EOTS, **toygun)
            out = FusedTrackC()
            rc = self.lib.fuse_kaan_sensors(
                bool(emcon_silent),
                ctypes.byref(m),
                ctypes.byref(k),
                ctypes.byref(t),
                ctypes.byref(out),
            )
            return {
                "rc": rc,
                "fused_az_mdeg": out.fused_az_mdeg,
                "fused_el_mdeg": out.fused_el_mdeg,
                "trust_milli": out.trust_milli,
                "risk_milli": out.risk_milli,
                "active_sources": out.active_sources,
                "passive_only": bool(out.passive_only),
                "finma_approved": bool(out.finma_approved),
                "backend": self.backend_mode(),
            }

        active = []
        if (not emcon_silent) and murad["valid"]:
            active.append(("murad", murad))
        if karat["valid"]:
            active.append(("karat", karat))
        if toygun["valid"]:
            active.append(("toygun", toygun))

        passive_only = emcon_silent or (not murad["valid"])
        if not active:
            return {
                "rc": FUSION_ERR_NO_TRACK,
                "fused_az_mdeg": 0,
                "fused_el_mdeg": 0,
                "trust_milli": 0,
                "risk_milli": 990,
                "active_sources": 0,
                "passive_only": passive_only,
                "finma_approved": False,
                "backend": self.backend_mode(),
            }

        names = {name for name, _ in active}
        if ("murad" in names) and ("karat" in names):
            if abs(murad["az_mdeg"] - karat["az_mdeg"]) > 1500:
                return {
                    "rc": FUSION_ERR_SPOOF_RISK,
                    "fused_az_mdeg": 0,
                    "fused_el_mdeg": 0,
                    "trust_milli": 180,
                    "risk_milli": 820,
                    "active_sources": len(active),
                    "passive_only": passive_only,
                    "finma_approved": False,
                    "backend": self.backend_mode(),
                }

        sum_w = sum(item["conf_milli"] for _, item in active)
        az = int(sum(item["az_mdeg"] * item["conf_milli"] for _, item in active) / sum_w)
        el = int(sum(item["el_mdeg"] * item["conf_milli"] for _, item in active) / sum_w)
        trust = int(sum_w / len(active))
        risk = 1000 - trust
        approved = risk <= FUSION_TAU_RISK_MILLI
        return {
            "rc": FUSION_OK if approved else FUSION_ERR_SPOOF_RISK,
            "fused_az_mdeg": az,
            "fused_el_mdeg": el,
            "trust_milli": trust,
            "risk_milli": risk,
            "active_sources": len(active),
            "passive_only": passive_only,
            "finma_approved": approved,
            "backend": self.backend_mode(),
        }