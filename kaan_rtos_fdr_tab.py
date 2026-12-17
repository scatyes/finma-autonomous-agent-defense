import tkinter as tk
from tkinter import ttk
from kaan_integration.kaan_rtos_mission_bridge import (
    CoreFrameC,
    KaanRtosMissionBridge,
    RcsBudgetSampleC,
    RtosWingmanNodeC,
    UnifiedCycleInputC,
    build_arinc429_word,
)


class RtosMissionFdrTab(ttk.Frame):
    def __init__(self, parent, bridge=None):
        super().__init__(parent, padding=10)
        self.bridge = bridge if bridge is not None else KaanRtosMissionBridge()
        self.last_verdict = None
        self.status_var = tk.StringVar(value="HAZIR | RTOS Dual-Bus (1553B + ARINC-429) & FDR Kara Kutu")
        self.seal_var = tk.StringVar(value="FDR MUHUR: BEKLEMEDE")
        self._build_ui()

    def _build_ui(self):
        hdr = ttk.Label(self, text="RTOS Cift Veri Yolu (MIL-STD-1553B + ARINC-429) & Kriptografik FDR Kara Kutu", font=("Segoe UI", 10, "bold"))
        hdr.pack(anchor="w", pady=(0, 6))

        btn_row = ttk.Frame(self)
        btn_row.pack(fill="x", pady=(0, 8))
        ttk.Button(btn_row, text="Nominal Dual-Bus Dongusu (ONAY)", command=self.run_nominal_cycle).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Risk Reddi (113 milli)", command=lambda: self.run_scenario(risk_milli=113)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Guven Reddi (860 milli)", command=lambda: self.run_scenario(confidence_milli=860)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="FDR Kurcalama Enjekte Et", command=self.inject_tamper_and_check).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="FDR Muhur Dogrula", command=self.verify_seal_only).pack(side="left")

        ttk.Label(self, textvariable=self.status_var, foreground="#0B5394").pack(anchor="w", pady=(0, 4))
        ttk.Label(self, textvariable=self.seal_var, foreground="#134F5C").pack(anchor="w", pady=(0, 8))

        self.log_box = tk.Text(self, height=16, wrap="word", font=("Consolas", 9))
        self.log_box.pack(fill="both", expand=True)

    def _log(self, msg: str):
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")

    def _build_default_inputs(self, risk_milli: int = 9, confidence_milli: int = 990):
        rcs = RcsBudgetSampleC(12000, 0, 100, 180, 90, risk_milli, confidence_milli, 1)
        frame = CoreFrameC(0x1234, 1, confidence_milli, risk_milli, 400, 1200, rcs)
        core_in = UnifiedCycleInputC(frame, 1, 2, True, False, True)
        bus_words = [0xA501, 0x1234, 0x0009, 0x03DE]
        fleet = [
            RtosWingmanNodeC(1, 0, 82, 90, 920, 990),
            RtosWingmanNodeC(2, 1, 76, 85, 880, 988),
        ]
        a429 = build_arinc429_word(0x01, 0x123, 3, True)
        return bus_words, core_in, fleet, a429

    def run_scenario(self, risk_milli: int = 9, confidence_milli: int = 990):
        bus_words, core_in, fleet, a429 = self._build_default_inputs(risk_milli=risk_milli, confidence_milli=confidence_milli)
        v = self.bridge.execute_cycle(bus_words, core_in, 0, fleet, arinc429_word=a429)
        self.last_verdict = v
        verdict_txt = "ONAY" if v.approved else f"RED (status={v.status}, core={v.core_status})"
        seal_txt = "FDR_SEAL_OK (rc=0)" if v.fdr_verify_rc == 0 else f"FDR_TAMPER_ALERT (rc={v.fdr_verify_rc})"
        self.status_var.set(
            f"KARAR: {verdict_txt} | mask=0x{v.stage_mask:02X} | 1553B={v.bus_rc} | A429={v.arinc429_rc} | Wingman=#{v.assigned_unit_id}"
        )
        self.seal_var.set(f"FDR MUHUR: {seal_txt} | rec_rc={v.fdr_record_rc}")
        self._log(
            f"[CYCLE] risk={risk_milli}m conf={confidence_milli}m -> {verdict_txt} | mask=0x{v.stage_mask:02X} | unit={v.assigned_unit_id} | {seal_txt}"
        )
        return v

    def run_nominal_cycle(self):
        return self.run_scenario(risk_milli=9, confidence_milli=990)

    def verify_seal_only(self):
        rc = self.bridge.verify_fdr_seal()
        seal_txt = "FDR_SEAL_OK (rc=0)" if rc == 0 else f"FDR_TAMPER_ALERT (rc={rc})"
        self.seal_var.set(f"FDR MUHUR: {seal_txt}")
        self._log(f"[VERIFY] {seal_txt}")
        return rc

    def inject_tamper_and_check(self, byte_offset: int = 8):
        self.bridge.inject_fdr_tamper(byte_offset=byte_offset)
        rc = self.verify_seal_only()
        self._log(f"[TAMPER] offset={byte_offset} kurcalama enjekte edildi -> rc={rc}")
        return rc

