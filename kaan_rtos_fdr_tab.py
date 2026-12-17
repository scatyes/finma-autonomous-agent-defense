import tkinter as tk
from tkinter import ttk
from kaan_integration.kaan_rtos_mission_bridge import CoreFrameC, KaanRtosMissionBridge, RcsBudgetSampleC, RtosWingmanNodeC, UnifiedCycleInputC, build_arinc429_word

class RtosMissionFdrTab(ttk.Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.bridge = None
        self.status_var = tk.StringVar(value="HAZIR (1553B + ARINC-429 + FDR)")
        self.bus_var = tk.StringVar(value="Bus: -")
        self.fdr_var = tk.StringVar(value="FDR Muhur: -")
        ttk.Label(self, text="RTOS Cift Veri Yolu (1553B + ARINC-429) & Kriptografik FDR Kara Kutu").pack(anchor="w", padx=8, pady=4)
        ttk.Label(self, textvariable=self.status_var).pack(anchor="w", padx=8, pady=2)
        ttk.Label(self, textvariable=self.bus_var).pack(anchor="w", padx=8, pady=2)
        ttk.Label(self, textvariable=self.fdr_var).pack(anchor="w", padx=8, pady=2)
        row = ttk.Frame(self); row.pack(anchor="w", padx=8, pady=6)
        ttk.Button(row, text="Nominal Dongu + FDR", command=self.run_nominal_cycle).pack(side="left", padx=2)
        ttk.Button(row, text="Sinir Reddi (113m Risk)", command=self.run_risk_reject_cycle).pack(side="left", padx=2)
        ttk.Button(row, text="FDR Kurcalama Testi", command=self.run_tamper_check).pack(side="left", padx=2)

    def _get_bridge(self):
        if self.bridge is None: self.bridge = KaanRtosMissionBridge()
        return self.bridge

    def run_cycle(self, risk_milli=19, confidence_milli=985):
        b = self._get_bridge()
        rcs = RcsBudgetSampleC(12000, 0, 90, 70, 40, risk_milli, confidence_milli, 1)
        inp = UnifiedCycleInputC(CoreFrameC(0x1234, 1, confidence_milli, risk_milli, 350, 1100, rcs), 1, 1, False, False, True)
        cmd_ok = (5 << 11) | (1 << 10) | (2 << 5) | 1
        sts_ok = 5 << 11
        fleet = [RtosWingmanNodeC(11, 1, 80, 90, 950, 992), RtosWingmanNodeC(12, 2, 75, 50, 900, 860)]
        v = b.execute_cycle([cmd_ok, 0x2468, sts_ok], inp, 1, fleet, build_arinc429_word(0x10, 0x555, ssm=3, valid_parity=True))
        self.status_var.set(f"{'ONAY' if v.approved else f'BLOK:{v.status}'} | Mask=0x{v.stage_mask:02X} | Wingman={v.assigned_unit_id}")
        self.bus_var.set(f"1553B={v.bus_rc} | A429={v.arinc429_rc} | Risk={risk_milli}m | Guven={confidence_milli}m")
        self.fdr_var.set(f"FDR Kayit={v.fdr_record_rc} | HMAC={'OK' if v.fdr_verify_rc == 0 else v.fdr_verify_rc}")
        return v

    def run_nominal_cycle(self): return self.run_cycle(19, 985)
    def run_risk_reject_cycle(self): return self.run_cycle(113, 985)
    def run_tamper_check(self):
        b = self._get_bridge(); self.run_nominal_cycle(); b.inject_fdr_tamper(8); rc = b.verify_fdr_seal()
        self.fdr_var.set(f"KURCALAMA TESPIT EDILDI (rc={rc})" if rc != 0 else "UYARI")
        return rc
