import tkinter as tk
from tkinter import ttk
import threading
import time
from datetime import datetime
from kaan_c_ctypes_bridge import (
    KaanCtypesBridge,
    ROLE_SEAD_SUPPRESSION,
    ROLE_ISR_RECON,
)

class ScenarioBridgeAdapter:
    def __init__(self):
        self.c_bridge = KaanCtypesBridge()

    def get_backend_label(self):
        return self.c_bridge.get_backend_mode()

    def get_scenario_names(self):
        return [
            "SCENARIO_1_NOMINAL_SWARM_ESCORT",
            "SCENARIO_2_EW_JAMMING_HANDOFF",
            "SCENARIO_3_0xDEAD_INJECTION_BLOCK",
        ]

    def run_step(self, scenario_name, tick):
        blocked = ("0xDEAD" in scenario_name) and tick >= 2
        ew_deg = ("EW" in scenario_name) and tick >= 3
        words = [0x0822, 0xDEAD, 0x0800] if blocked else [0x0822, 0x1001, 0x0800]
        bus_res = self.c_bridge.decode_mil1553_packet(words)

        fleet = [
            {"unit_id": 1, "role": ROLE_SEAD_SUPPRESSION, "fuel_pct": 85, "ammo_pct": 90,
             "link_milli": 520 if ew_deg else 950, "trust_milli": 11 if blocked else 994},
            {"unit_id": 2, "role": ROLE_ISR_RECON, "fuel_pct": 90, "ammo_pct": 50,
             "link_milli": 480 if ew_deg else 920, "trust_milli": 11 if blocked else 991},
        ]
        order = self.c_bridge.assign_swarm_task(ROLE_SEAD_SUPPRESSION, fleet)
        approved = bus_res["finma_approved"] and order["finma_approved"]
        trust_val = 0.011 if blocked else (0.986 if ew_deg else 0.994)

        return {
            "tick": tick,
            "bus_status": "BLOCKED_0xDEAD" if bus_res["blocked"] else ("EW_DEGRADED" if ew_deg else "MIL1553_OK"),
            "finma_gate": "PASS (HMAC_OK)" if approved else "REJECT (T<0.019)",
            "trust_score": trust_val,
            "kizilelma_01": "SEAD_LEAD" if approved else "HOLD_SAFE",
            "anka_3_02": "ISR_OVERWATCH" if approved else "RTB_SAFE",
            "backend": self.get_backend_label(),
        }

class LiveScenarioTab(ttk.Frame):
    def __init__(self, parent, runner=None):
        super().__init__(parent)
        self.runner = runner if runner else ScenarioBridgeAdapter()
        self.running = False
        self.tick = 0
        self._build_ui()

    def _build_ui(self):
        ctrl = ttk.LabelFrame(self, text="Canli Taktik Senaryo Kontrolu", padding=8)
        ctrl.pack(fill="x", padx=8, pady=6)

        ttk.Label(ctrl, text="Senaryo:").pack(side="left", padx=4)
        self.scenario_var = tk.StringVar()
        names = self.runner.get_scenario_names()
        self.combo = ttk.Combobox(ctrl, textvariable=self.scenario_var, values=names, state="readonly", width=36)
        if names:
            self.combo.current(0)
        self.combo.pack(side="left", padx=6)

        self.btn_start = ttk.Button(ctrl, text="Baslat", command=self.start_run)
        self.btn_start.pack(side="left", padx=4)
        self.btn_stop = ttk.Button(ctrl, text="Durdur", command=self.stop_run, state="disabled")
        self.btn_stop.pack(side="left", padx=4)
        self.btn_clear = ttk.Button(ctrl, text="Temizle", command=self.clear_log)
        self.btn_clear.pack(side="left", padx=4)

        backend_txt = getattr(self.runner, "get_backend_label", lambda: "SIL")()
        ttk.Label(ctrl, text=f"[{backend_txt}]", font=("Consolas", 9, "bold")).pack(side="right", padx=6)

        status_frame = ttk.LabelFrame(self, text="Anlik Aviyonik & Suru Durumu", padding=8)
        status_frame.pack(fill="x", padx=8, pady=4)

        self.lbl_gate = ttk.Label(status_frame, text="FINMA Gate: BEKLEMEDE", font=("Consolas", 10, "bold"))
        self.lbl_gate.pack(side="left", padx=12)
        self.lbl_trust = ttk.Label(status_frame, text="Guven Skoru: ---", font=("Consolas", 10))
        self.lbl_trust.pack(side="left", padx=12)
        self.lbl_wingmen = ttk.Label(status_frame, text="Kol Ucagi: KIZILELMA-01 / ANKA-3-02", font=("Consolas", 10))
        self.lbl_wingmen.pack(side="left", padx=12)

        log_frame = ttk.LabelFrame(self, text="MIL-STD-1553B -> FINMA -> Wingman Telemetri Akisi", padding=6)
        log_frame.pack(fill="both", expand=True, padx=8, pady=6)

        self.log_text = tk.Text(log_frame, height=16, bg="#0f172a", fg="#e2e8f0", font=("Consolas", 9))
        self.log_text.pack(fill="both", expand=True)

    def start_run(self):
        if self.running:
            return
        self.running = True
        self.tick = 0
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")
        threading.Thread(target=self._loop, daemon=True).start()

    def stop_run(self):
        self.running = False
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled")

    def clear_log(self):
        self.log_text.delete("1.0", tk.END)

    def _loop(self):
        sc_name = self.scenario_var.get()
        while self.running and self.tick < 10:
            res = self.runner.run_step(sc_name, self.tick)
            self.after(0, self._update_view, res)
            self.tick += 1
            time.sleep(0.5)
        self.after(0, self.stop_run)

    def _update_view(self, res):
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        gate = res.get("finma_gate", "UNKNOWN")
        trust = res.get("trust_score", 0.0)
        kizil = res.get("kizilelma_01", "-")
        anka = res.get("anka_3_02", "-")
        bus = res.get("bus_status", "-")

        self.lbl_gate.config(text=f"FINMA Gate: {gate}")
        self.lbl_trust.config(text=f"Guven Skoru: {trust:.3f}")
        self.lbl_wingmen.config(text=f"KIZILELMA-01: {kizil} | ANKA-3-02: {anka}")

        line = f"[{ts}] T+{res.get('tick',0):02d} | BUS:{bus} | {gate} | T={trust:.3f} | KZL:{kizil} | ANK:{anka}\n"
        self.log_text.insert(tk.END, line)
        self.log_text.see(tk.END)