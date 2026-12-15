import ctypes
import os
HMD_TAU_RISK_MILLI = 19
HMD_MIN_TRUST_MILLI = 985
HMD_FOV_HALF_MDEG = 20000
HMD_OK = 0
HMD_ERR_OUT_OF_FOV = -2
SYM_SUPPRESSED = 0
SYM_FRIENDLY = 1
SYM_VERIFIED_THREAT = 2
SYM_SPOOF_ALERT = 3
class TulgarTrackC(ctypes.Structure):
    _fields_ = [
        ('track_id', ctypes.c_uint16), ('rel_az_mdeg', ctypes.c_int32),
        ('rel_el_mdeg', ctypes.c_int32), ('hostile', ctypes.c_bool),
        ('threat_level', ctypes.c_uint8), ('trust_milli', ctypes.c_uint16),
        ('risk_milli', ctypes.c_uint16),
    ]
class TulgarCueC(ctypes.Structure):
    _fields_ = [
        ('track_id', ctypes.c_uint16), ('symbology', ctypes.c_int),
        ('priority', ctypes.c_uint8), ('finma_verified', ctypes.c_bool),
        ('status_code', ctypes.c_int32),
    ]
class KaanTulgarBridge:
    def __init__(self, dll_path='kaan_tulgar_hmd.dll'):
        self.lib = None
        p = os.path.abspath(dll_path)
        if os.path.exists(p):
            try:
                lib = ctypes.CDLL(p)
                lib.filter_tulgar_cue.argtypes = [ctypes.POINTER(TulgarTrackC), ctypes.POINTER(TulgarCueC)]
                lib.filter_tulgar_cue.restype = ctypes.c_int
                self.lib = lib
            except (OSError, AttributeError):
                self.lib = None
    def backend_mode(self):
        return 'NATIVE_C_CTYPES' if self.lib else 'PYTHON_SIL_FALLBACK'
    def filter_cue(self, trk):
        if self.lib:
            t, o = TulgarTrackC(**trk), TulgarCueC()
            rc = self.lib.filter_tulgar_cue(ctypes.byref(t), ctypes.byref(o))
            return {'rc': rc, 'track_id': o.track_id, 'symbology': o.symbology, 'priority': o.priority, 'finma_verified': bool(o.finma_verified), 'backend': self.backend_mode()}
        if abs(trk['rel_az_mdeg']) > HMD_FOV_HALF_MDEG or abs(trk['rel_el_mdeg']) > HMD_FOV_HALF_MDEG:
            return {'rc': HMD_ERR_OUT_OF_FOV, 'track_id': trk['track_id'], 'symbology': SYM_SUPPRESSED, 'priority': 0, 'finma_verified': False, 'backend': self.backend_mode()}
        if trk['trust_milli'] < HMD_MIN_TRUST_MILLI or trk['risk_milli'] > HMD_TAU_RISK_MILLI:
            return {'rc': HMD_OK, 'track_id': trk['track_id'], 'symbology': SYM_SPOOF_ALERT, 'priority': 9, 'finma_verified': False, 'backend': self.backend_mode()}
        sym = SYM_VERIFIED_THREAT if trk['hostile'] else SYM_FRIENDLY
        prio = (5 + trk['threat_level']) if trk['hostile'] else 2
        return {'rc': HMD_OK, 'track_id': trk['track_id'], 'symbology': sym, 'priority': prio, 'finma_verified': True, 'backend': self.backend_mode()}
