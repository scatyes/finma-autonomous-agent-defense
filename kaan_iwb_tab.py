import tkinter as tk
from tkinter import ttk
from kaan_iwb_bridge import (
    KaanIwbBridge,
    WPN_GOKDOGAN,
    WPN_BOZDOGAN,
    WPN_GOKHAN,
    WPN_SOM_J,
)

WEAPON_MAP = {
    "GOKDOGAN": WPN_GOKDOGAN,
    "BOZDOGAN": WPN_BOZDOGAN,
    "GOKHAN": WPN_GOKHAN,
    "SOM-J": WPN_SOM_J,
}

class IwbGateTab(ttk.Frame):
    def __init__(self, parent, bridge=None):
        super().__init__(parent)
        self.bridge = bridge if bridge else KaanIwbBridge()
        self.wpn_var = tk.StringVar(value="GOKDOGAN")
        self.out_label = ttk.Label(self, text="", padding=12)
        self.out_label.pack(fill="x", padx=8, pady=6)
        self.evaluate()

    def evaluate(self):
        wpn = WEAPON_MAP[self.wpn_var.get()]
        cmd = {
            "bay_id": 1,
            "weapon": wpn,
            "loaded": True,
            "target_locked": True,
            "trust_milli": 994,
            "risk_milli": 6,
            "door_open_ms": 1200,
            "rcs_delta_milli": 180,
        }
        r = self.bridge.evaluate(cmd)
        kapak = "ACIK" if r["open_door"] else "KAPALI"
        onay = "ONAYLI" if r["finma_approved"] else "RED"
        name = self.wpn_var.get()
        msg = f"Muhimmat: {name} | Kapak: {kapak} | FINMA: {onay}"
        self.out_label.config(text=msg)