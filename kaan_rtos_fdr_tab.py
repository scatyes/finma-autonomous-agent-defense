import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk
from kaan_integration.kaan_rtos_mission_bridge import CoreFrameC, KaanRtosMissionBridge, RcsBudgetSampleC, RtosWingmanNodeC, UnifiedCycleInputC, build_arinc429_word

def _canonical_json_bytes(payload_without_hash: dict) -> bytes:
    return json.dumps(payload_without_hash, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def compute_forensic_sha256(payload_without_hash: dict) -> str:
    return hashlib.sha256(_canonical_json_bytes(payload_without_hash)).hexdigest().upper()

def verify_forensic_report_file(json_path) -> bool:
    p = Path(json_path)
    data = json.loads(p.read_text(encoding="utf-8"))
    embedded_hash = str(data.get("sha256", "")).upper()
    if len(embedded_hash) != 64:
        return False
    body = {k: v for k, v in data.items() if k not in ("sha256", "sha256_prefix_12")}
    if compute_forensic_sha256(body) != embedded_hash:
        return False
    sidecar = p.with_suffix(p.suffix + ".sha256")
    if sidecar.exists() and sidecar.read_text(encoding="utf-8").strip().split()[0].upper() != embedded_hash:
        return False
    return True

class RtosMissionFdrTab(ttk.Frame):
    def __init__(self, parent, bridge=None):
        super().__init__(parent, padding=10)
        self.bridge = bridge if bridge is not None else KaanRtosMissionBridge()
        self.last_verdict = None
        self.cycle_history = []
        self.tamper_events = []
        self.status_var = tk.StringVar(value="HAZIR | RTOS Dual-Bus (1553B + ARINC-429) & FDR Kara Kutu")
        self.seal_var = tk.StringVar(value="FDR MUHUR: BEKLEMEDE")
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="RTOS Cift Veri Yolu (MIL-STD-1553B + ARINC-429) & Kriptografik FDR Kara Kutu", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 6))
        btn_row = ttk.Frame(self)
        btn_row.pack(fill="x", pady=(0, 8))
        ttk.Button(btn_row, text="Nominal Dual-Bus Dongusu (ONAY)", command=self.run_nominal_cycle).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Risk Reddi (113 milli)", command=lambda: self.run_scenario(risk_milli=113)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Guven Reddi (860 milli)", command=lambda: self.run_scenario(confidence_milli=860)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="FDR Kurcalama Enjekte Et", command=self.inject_tamper_and_check).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="FDR Muhur Dogrula", command=self.verify_seal_only).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Adli Rapor (JSON+SHA256)", command=self._export_via_dialog).pack(side="left")
        ttk.Label(self, textvariable=self.status_var, foreground="#0B5394").pack(anchor="w", pady=(0, 4))
        ttk.Label(self, textvariable=self.seal_var, foreground="#134F5C").pack(anchor="w", pady=(0, 8))
        self.log_box = tk.Text(self, height=16, wrap="word", font=("Consolas", 9))
        self.log_box.pack(fill="both", expand=True)

    def _log(self, msg: str):
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")

    def _ensure_history_buffers(self):
        if not hasattr(self, "cycle_history"):
            self.cycle_history = []
        if not hasattr(self, "tamper_events"):
            self.tamper_events = []

    def _build_default_inputs(self, risk_milli: int = 9, confidence_milli: int = 990):
        rcs = RcsBudgetSampleC(12000, 0, 100, 180, 90, risk_milli, confidence_milli, 1)
        frame = CoreFrameC(0x1234, 1, confidence_milli, risk_milli, 400, 1200, rcs)
        core_in = UnifiedCycleInputC(frame, 1, 2, True, False, True)
        bus_words = [0xA501, 0x1234, 0x0009, 0x03DE]
        fleet = [RtosWingmanNodeC(1, 0, 82, 90, 920, 990), RtosWingmanNodeC(2, 1, 76, 85, 880, 988)]
        return bus_words, core_in, fleet, build_arinc429_word(0x01, 0x123, 3, True)

    def run_scenario(self, risk_milli: int = 9, confidence_milli: int = 990):
        self._ensure_history_buffers()
        bus_words, core_in, fleet, a429 = self._build_default_inputs(risk_milli=risk_milli, confidence_milli=confidence_milli)
        v = self.bridge.execute_cycle(bus_words, core_in, 0, fleet, arinc429_word=a429)
        self.last_verdict = v
        self.cycle_history.append({"seq": len(self.cycle_history) + 1, "risk_milli": int(risk_milli), "confidence_milli": int(confidence_milli), "status": int(v.status), "approved": bool(v.approved), "bus_rc": int(v.bus_rc), "arinc429_rc": int(v.arinc429_rc), "stage_mask": int(v.stage_mask), "core_status": int(v.core_status), "routed_partition": int(v.routed_partition), "action_code": int(v.action_code), "assigned_unit_id": int(v.assigned_unit_id), "swarm_risk_milli": int(v.swarm_risk_milli), "swarm_utility_score": int(v.swarm_utility_score), "swarm_approved": bool(v.swarm_approved), "fdr_record_rc": int(v.fdr_record_rc), "fdr_verify_rc": int(v.fdr_verify_rc)})
        verdict_txt = "ONAY" if v.approved else f"RED (status={v.status}, core={v.core_status})"
        seal_txt = "FDR_SEAL_OK (rc=0)" if v.fdr_verify_rc == 0 else f"FDR_TAMPER_ALERT (rc={v.fdr_verify_rc})"
        self.status_var.set(f"KARAR: {verdict_txt} | mask=0x{v.stage_mask:02X} | 1553B={v.bus_rc} | A429={v.arinc429_rc} | Wingman=#{v.assigned_unit_id}")
        self.seal_var.set(f"FDR MUHUR: {seal_txt} | rec_rc={v.fdr_record_rc}")
        self._log(f"[CYCLE] risk={risk_milli}m conf={confidence_milli}m -> {verdict_txt} | mask=0x{v.stage_mask:02X} | unit={v.assigned_unit_id} | {seal_txt}")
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
        self._ensure_history_buffers()
        self.bridge.inject_fdr_tamper(byte_offset=byte_offset)
        rc = self.verify_seal_only()
        self.tamper_events.append({"byte_offset": int(byte_offset), "post_tamper_verify_rc": int(rc)})
        self._log(f"[TAMPER] offset={byte_offset} kurcalama enjekte edildi -> rc={rc}")
        return rc

    def build_forensic_payload(self, exported_at_utc: str = None) -> dict:
        self._ensure_history_buffers()
        seal_rc = int(self.bridge.verify_fdr_seal())
        ts = exported_at_utc if exported_at_utc is not None else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        approved_count = sum(1 for item in self.cycle_history if item["approved"])
        body = {"schema": "KAAN_FINMA_FDR_FORENSIC_V1", "exported_at_utc": ts, "policy": {"mode": "FAIL_CLOSED", "risk_max_milli": 19, "confidence_min_milli": 985, "rcs_max_milli": 250, "ew_link_min_milli": 400, "fuel_min_pct": 15, "fdr_ring_slots": 64}, "fdr_seal_status": {"verify_rc": seal_rc, "integrity_valid": seal_rc == 0, "verdict": "FDR_SEAL_OK" if seal_rc == 0 else "FDR_TAMPER_ALERT"}, "summary": {"total_cycles": len(self.cycle_history), "approved_cycles": approved_count, "rejected_cycles": len(self.cycle_history) - approved_count, "tamper_injections": len(self.tamper_events)}, "cycles": list(self.cycle_history), "tamper_events": list(self.tamper_events)}
        digest = compute_forensic_sha256(body)
        payload = dict(body)
        payload["sha256"] = digest
        payload["sha256_prefix_12"] = digest[:12]
        return payload

    def export_forensic_report(self, output_path, exported_at_utc: str = None) -> dict:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        payload = self.build_forensic_payload(exported_at_utc=exported_at_utc)
        out_p.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        out_p.with_suffix(out_p.suffix + ".sha256").write_text(f"{payload['sha256']}  {out_p.name}\n", encoding="utf-8")
        self._log(f"[EXPORT] {out_p.name} | SHA-256={payload['sha256_prefix_12']}")
        return payload

    def _export_via_dialog(self):
        target = filedialog.asksaveasfilename(title="Ucus Sonrasi FDR Adli Raporu Kaydet", defaultextension=".json", initialfile="kaan_fdr_forensic_report.json", filetypes=[("JSON Adli Rapor", "*.json")])
        if target:
            self.export_forensic_report(target)