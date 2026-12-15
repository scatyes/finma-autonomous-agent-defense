import tkinter as tk
from tkinter import ttk
from kaan_rcs_budget_bridge import (
    BAND_NAMES,
    RcsBudgetSample,
    evaluate_havset_fresec_rcs,
)

class RcsBudgetTab(ttk.Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.status_var = tk.StringVar(value="HAZIR")
        self.detail_var = tk.StringVar(value="-")
        ttk.Label(self, text="HAVSET / FRESEC RCS Butcesi").pack(anchor="w", padx=8, pady=4)
        ttk.Label(self, textvariable=self.status_var).pack(anchor="w", padx=8, pady=2)
        ttk.Label(self, textvariable=self.detail_var).pack(anchor="w", padx=8, pady=2)

    def apply_sample(self, sample: RcsBudgetSample):
        verdict = evaluate_havset_fresec_rcs(sample)
        band_txt = BAND_NAMES.get(sample.band, "?")
        self.status_var.set("ONAY" if verdict.approved else f"BLOK: {verdict.reason}")
        self.detail_var.set(
            f"Bant={band_txt} | Aci={sample.aspect_mdeg} mdeg | "
            f"Delta={verdict.total_delta_milli}/{verdict.effective_budget_milli} milli"
        )
        return verdict
