import tkinter as tk
from tkinter import ttk
from kaan_sensor_fusion_bridge import KaanSensorFusionBridge


class SensorFusionTab(ttk.Frame):
    def __init__(self, parent, bridge=None):
        super().__init__(parent)
        self.bridge = bridge if bridge else KaanSensorFusionBridge()
        self.emcon_var = tk.BooleanVar(value=True)
        self.mode_var = tk.StringVar(value="NOMINAL_PASIF")
        self._build_ui()
        self.evaluate()

    def _build_ui(self):
        top = ttk.LabelFrame(self, text="MURAD 600-A / KARAT / TOYGUN Fuzyon", padding=8)
        top.pack(fill="x", padx=8, pady=6)
        ttk.Checkbutton(
            top, text="EMCON (MURAD Kapali)", variable=self.emcon_var, command=self.evaluate
        ).pack(side="left", padx=6)
        modes = ["NOMINAL_PASIF", "AKTIF_PASIF_UYUMLU", "AESA_SPOOF_SAPMA"]
        box = ttk.Combobox(top, textvariable=self.mode_var, values=modes, state="readonly", width=24)
        box.pack(side="left", padx=6)
        ttk.Button(top, text="Hesapla", command=self.evaluate).pack(side="left", padx=4)
        ttk.Label(top, text=f"[{self.bridge.backend_mode()}]").pack(side="right", padx=6)
        self.out_label = ttk.Label(self, text="", font=("Consolas", 10), padding=12)
        self.out_label.pack(fill="x", padx=8, pady=6)

    def _sample_inputs(self, mode):
        if mode == "NOMINAL_PASIF":
            self.emcon_var.set(True)
            return (
                {"valid": False, "az_mdeg": 12000, "el_mdeg": 2500, "conf_milli": 990},
                {"valid": True, "az_mdeg": 12020, "el_mdeg": 2490, "conf_milli": 992},
                {"valid": True, "az_mdeg": 11990, "el_mdeg": 2510, "conf_milli": 990},
            )
        if mode == "AKTIF_PASIF_UYUMLU":
            self.emcon_var.set(False)
            return (
                {"valid": True, "az_mdeg": 12010, "el_mdeg": 2500, "conf_milli": 994},
                {"valid": True, "az_mdeg": 12020, "el_mdeg": 2495, "conf_milli": 990},
                {"valid": True, "az_mdeg": 12000, "el_mdeg": 2505, "conf_milli": 989},
            )
        self.emcon_var.set(False)
        return (
            {"valid": True, "az_mdeg": 16500, "el_mdeg": 2500, "conf_milli": 990},
            {"valid": True, "az_mdeg": 12000, "el_mdeg": 2500, "conf_milli": 992},
            {"valid": True, "az_mdeg": 12010, "el_mdeg": 2505, "conf_milli": 991},
        )

    def evaluate(self):
        murad, karat, toygun = self._sample_inputs(self.mode_var.get())
        res = self.bridge.fuse(self.emcon_var.get(), murad, karat, toygun)
        durum = "ONAYLI" if res["finma_approved"] else "RED (T>0.019)"
        pasif = "PASIF" if res["passive_only"] else "AKTIF+PASIF"
        az, el = res["fused_az_mdeg"], res["fused_el_mdeg"]
        txt = f"Mod: {pasif} | Kaynak: {res['active_sources']} | Az/El: {az}/{el} mdeg | Risk: {res['risk_milli']} milli | FINMA: {durum}"
        self.out_label.config(text=txt)
