import tkinter as tk
from tkinter import ttk
from kaan_tulgar_bridge import (
    KaanTulgarBridge,
    SYM_FRIENDLY,
    SYM_VERIFIED_THREAT,
    SYM_SPOOF_ALERT,
)

SYM_NAMES = {
    SYM_FRIENDLY: "DOST",
    SYM_VERIFIED_THREAT: "DOGRULANMIS_TEHDIT",
    SYM_SPOOF_ALERT: "SPOOF_UYARI",
}

class TulgarHmdTab(ttk.Frame):
    def __init__(self, parent, bridge=None):
        super().__init__(parent)
        self.bridge = bridge if bridge else KaanTulgarBridge()
        self.out_label = ttk.Label(self, text="", padding=12)
        self.out_label.pack(fill="x", padx=8, pady=6)
        self.evaluate()

    def evaluate(self):
        trk = {
            "track_id": 101,
            "rel_az_mdeg": 3200,
            "rel_el_mdeg": -1100,
            "hostile": True,
            "threat_level": 3,
            "trust_milli": 992,
            "risk_milli": 8,
        }
        r = self.bridge.filter_cue(trk)
        lbl = SYM_NAMES.get(r["symbology"], "GIZLI")
        tid = r["track_id"]
        prio = r["priority"]
        txt = f"Iz #{tid} | Sembol: {lbl} | Oncelik: {prio}"
        self.out_label.config(text=txt)
