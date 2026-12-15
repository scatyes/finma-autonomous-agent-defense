import tkinter as tk
from tkinter import ttk
from kaan_havset_bridge import HavsetRcsInput, eval_havset_rcs

class HavsetFresecTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.status_var = tk.StringVar(value="HAZIR")
        ttk.Label(self, text="HAVSET / FRESEC RCS Butcesi").pack(anchor="w", padx=8, pady=4)
        ttk.Button(self, text="Nominal X-Band Test", command=self.run_nominal).pack(anchor="w", padx=8)
        ttk.Label(self, textvariable=self.status_var).pack(anchor="w", padx=8, pady=6)

    def run_nominal(self):
        res = eval_havset_rcs(HavsetRcsInput(1200, 1000, 110, 80, 12, 992, 0))
        state = "ONAY" if res.approved else f"RED({res.reason_code})"
        self.status_var.set(f"{state} | RCS={res.effective_rcs_milli} milli")
        return res
