import ctypes
import os

FINMA_TAU_THRESHOLD_MILLI = 19
MIL1553_MAX_DATA_WORDS = 32
BUS_OK = 0
BUS_ERR_NULL_PTR = -1
BUS_ERR_PARITY = -2
BUS_ERR_LENGTH = -3
BUS_ERR_INJECTION_BLOCKED = -4

SWARM_MAX_UNITS = 8
SWARM_OK = 0
SWARM_ERR_NO_TRUSTED_UNIT = -3

ROLE_SEAD_SUPPRESSION = 1
ROLE_ISR_RECON = 2
ROLE_AEW_ESCORT = 3
ROLE_STRIKE = 4

class Mil1553FrameC(ctypes.Structure):
    _fields_ = [
        ("rt_address", ctypes.c_uint8),
        ("tr_bit", ctypes.c_bool),
        ("subaddress", ctypes.c_uint8),
        ("word_count", ctypes.c_uint8),
        ("data_words", ctypes.c_uint16 * MIL1553_MAX_DATA_WORDS),
        ("status_word", ctypes.c_uint16),
        ("risk_milli", ctypes.c_uint16),
        ("finma_approved", ctypes.c_bool),
    ]

class Arinc429WordC(ctypes.Structure):
    _fields_ = [
        ("label_octal", ctypes.c_uint8),
        ("sdi", ctypes.c_uint8),
        ("data_field", ctypes.c_uint32),
        ("ssm", ctypes.c_uint8),
        ("odd_parity_ok", ctypes.c_bool),
        ("risk_milli", ctypes.c_uint16),
        ("finma_approved", ctypes.c_bool),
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

class KaanCtypesBridge:
    def __init__(self, dll_path="kaan_rtos_core.dll"):
        self.dll_path = os.path.abspath(dll_path)
        self.lib = None
        self.native_loaded = False
        if os.path.exists(self.dll_path):
            try:
                lib = ctypes.CDLL(self.dll_path)
                lib.decode_mil1553_packet.argtypes = [
                    ctypes.POINTER(ctypes.c_uint16),
                    ctypes.c_size_t,
                    ctypes.POINTER(Mil1553FrameC),
                ]
                lib.decode_mil1553_packet.restype = ctypes.c_int

                lib.decode_arinc429_word.argtypes = [
                    ctypes.c_uint32,
                    ctypes.POINTER(Arinc429WordC),
                ]
                lib.decode_arinc429_word.restype = ctypes.c_int

                lib.rtos_assign_swarm_task.argtypes = [
                    ctypes.c_int,
                    ctypes.POINTER(RtosWingmanNodeC),
                    ctypes.c_size_t,
                    ctypes.POINTER(RtosSwarmOrderC),
                ]
                lib.rtos_assign_swarm_task.restype = ctypes.c_int

                self.lib = lib
                self.native_loaded = True
            except (OSError, AttributeError):
                self.lib = None

    def get_backend_mode(self):
        return "NATIVE_C_CTYPES" if self.native_loaded else "PYTHON_SIL_FALLBACK"

    def decode_mil1553_packet(self, words):
        n = len(words)
        if self.native_loaded and n > 0:
            arr = (ctypes.c_uint16 * n)(*[w & 0xFFFF for w in words])
            out = Mil1553FrameC()
            rc = self.lib.decode_mil1553_packet(arr, n, ctypes.byref(out))
            return {
                "rc": rc,
                "rt_address": out.rt_address,
                "subaddress": out.subaddress,
                "word_count": out.word_count,
                "risk_milli": out.risk_milli,
                "finma_approved": bool(out.finma_approved),
                "blocked": rc == BUS_ERR_INJECTION_BLOCKED,
                "backend": self.get_backend_mode(),
            }
        has_dead = any((w & 0xFFFF) in (0xDEAD, 0xADDE) for w in words)
        return {
            "rc": BUS_ERR_INJECTION_BLOCKED if has_dead else BUS_OK,
            "rt_address": (words[0] >> 11) & 0x1F if n > 0 else 0,
            "subaddress": (words[0] >> 5) & 0x1F if n > 0 else 0,
            "word_count": max(0, n - 2),
            "risk_milli": 999 if has_dead else 8,
            "finma_approved": not has_dead,
            "blocked": has_dead,
            "backend": self.get_backend_mode(),
        }

    def decode_arinc429_word(self, word32: int):
        w = word32 & 0xFFFFFFFF
        if self.native_loaded:
            out = Arinc429WordC()
            rc = self.lib.decode_arinc429_word(w, ctypes.byref(out))
            return {
                "rc": rc,
                "label_octal": out.label_octal,
                "sdi": out.sdi,
                "data_field": out.data_field,
                "ssm": out.ssm,
                "odd_parity_ok": bool(out.odd_parity_ok),
                "risk_milli": out.risk_milli,
                "finma_approved": bool(out.finma_approved),
                "backend": self.get_backend_mode(),
            }
        odd_ok = (bin(w).count("1") % 2) == 1
        ssm = (w >> 29) & 0x03
        approved = odd_ok and (ssm == 3)
        return {
            "rc": BUS_OK if odd_ok else BUS_ERR_PARITY,
            "label_octal": w & 0xFF,
            "sdi": (w >> 8) & 0x03,
            "data_field": (w >> 10) & 0x7FFFF,
            "ssm": ssm,
            "odd_parity_ok": odd_ok,
            "risk_milli": 5 if approved else 850,
            "finma_approved": approved,
            "backend": self.get_backend_mode(),
        }

    def assign_swarm_task(self, required_role: int, fleet_dicts):
        count = len(fleet_dicts)
        if self.native_loaded and count > 0:
            arr = (RtosWingmanNodeC * count)()
            for i, u in enumerate(fleet_dicts):
                arr[i] = RtosWingmanNodeC(
                    unit_id=u["unit_id"],
                    role=u["role"],
                    fuel_pct=u["fuel_pct"],
                    ammo_pct=u["ammo_pct"],
                    link_milli=u["link_milli"],
                    trust_milli=u["trust_milli"],
                )
            order = RtosSwarmOrderC()
            rc = self.lib.rtos_assign_swarm_task(required_role, arr, count, ctypes.byref(order))
            return {
                "rc": rc,
                "assigned_unit_id": order.assigned_unit_id,
                "risk_milli": order.risk_milli,
                "utility_score": order.utility_score,
                "finma_approved": bool(order.finma_approved),
                "status_code": order.status_code,
                "backend": self.get_backend_mode(),
            }
        best = None
        for u in fleet_dicts:
            if u["trust_milli"] >= 985 and u["link_milli"] >= 400 and u["fuel_pct"] >= 15:
                score = u["trust_milli"] + u["link_milli"] + (500 if u["role"] == required_role else 0)
                if best is None or score > best[0]:
                    best = (score, u["unit_id"])
        if best is None:
            return {
                "rc": SWARM_ERR_NO_TRUSTED_UNIT,
                "assigned_unit_id": 0,
                "risk_milli": 990,
                "utility_score": 0,
                "finma_approved": False,
                "status_code": SWARM_ERR_NO_TRUSTED_UNIT,
                "backend": self.get_backend_mode(),
            }
        return {
            "rc": SWARM_OK,
            "assigned_unit_id": best[1],
            "risk_milli": 10,
            "utility_score": best[0],
            "finma_approved": True,
            "status_code": SWARM_OK,
            "backend": self.get_backend_mode(),
        }