import sys
import tkinter as tk
from tkinter import ttk
from pathlib import Path

KAAN_DIR = Path(__file__).resolve().parent
if str(KAAN_DIR) not in sys.path:
    sys.path.insert(0, str(KAAN_DIR))

from kaan_finma_bridge import KaanFinmaBridge, FlightMode

class KaanTacticalGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("KAAN x FINMA Core v5.2 | Aviyonik Taktik Komuta & Siber Savunma Merkezi")
        self.root.geometry("980x640")
        self.root.configure(bg="#0b132b")

        self.port_counter = 19700
        self.current_mode = FlightMode.MANNED
        self.bridge = KaanFinmaBridge(mode=self.current_mode, gateway_port=self.port_counter)

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self) -> None:
        header = tk.Frame(self.root, bg="#1c2541", pady=10, padx=15)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="MMU KAAN — FINMA CORE v5.2 (T=0.019) ENTEGRE AVİYONİK KONSOL",
            font=("Consolas", 13, "bold"),
            fg="#5bc0be",
            bg="#1c2541",
        ).pack(side=tk.LEFT)

        self.mode_lbl = tk.Label(
            header,
            text=f"AKTİF MOD: {self.current_mode.name}",
            font=("Consolas", 11, "bold"),
            fg="#ffd166",
            bg="#1c2541",
        )
        self.mode_lbl.pack(side=tk.RIGHT)

        ctrl_frame = tk.Frame(self.root, bg="#0b132b", pady=12, padx=15)
        ctrl_frame.pack(fill=tk.X)

        tk.Button(
            ctrl_frame,
            text="1. PILOTLU MODA GEÇ (DAL-B / DAL-C)",
            font=("Consolas", 10, "bold"),
            bg="#2b9348",
            fg="white",
            padx=12,
            pady=6,
            command=lambda: self._switch_mode(FlightMode.MANNED),
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            ctrl_frame,
            text="2. İNSANSIZ 6. NESİL MODA GEÇ (OTONOM KOMUTAN)",
            font=("Consolas", 10, "bold"),
            bg="#0077b6",
            fg="white",
            padx=12,
            pady=6,
            command=lambda: self._switch_mode(FlightMode.UNMANNED),
        ).pack(side=tk.LEFT)

        sim_frame = tk.LabelFrame(
            self.root,
            text=" CANLI ICD TELEMETRİ & ELEKTRONİK HARP / SİBER SALDIRI SENARYOLARI ",
            font=("Consolas", 10, "bold"),
            fg="#6fffe9",
            bg="#0b132b",
            padx=10,
            pady=10,
        )
        sim_frame.pack(fill=tk.X, padx=15, pady=5)

        buttons = [
            ("Normal Uçuş Telemetrisi (ICD-001)", "#2a9d8f", {
                "packet_id": "ICD-001_NORMAL", "target_partition": "DAL_B_MISSION_CORE", "write_request": False,
                "sensor_fused_val": 1.004, "reference_val": 1.0, "gnss_integrity_score": 0.99, "datalink_status": "OK", "payload": "NAV_LOCK_OK"
            }),
            ("GPS Spoofing Saldırısı (T > 0.019)", "#e76f51", {
                "packet_id": "ICD-002_SPOOF", "target_partition": "DAL_B_MISSION_CORE", "write_request": False,
                "sensor_fused_val": 1.045, "reference_val": 1.0, "gnss_integrity_score": 0.62, "datalink_status": "OK", "payload": "NAV_SHIFT"
            }),
            ("DAL-A Uçuş Kontrol İhlali", "#d62828", {
                "packet_id": "ICD-003_DALA_ATTACK", "target_partition": "DAL_A_FLIGHT_CONTROL", "write_request": True,
                "sensor_fused_val": 1.001, "reference_val": 1.0, "gnss_integrity_score": 0.98, "datalink_status": "OK", "payload": "OVERRIDE_ACTUATOR"
            }),
            ("AST & Ters Kod Enjeksiyonu", "#9b2226", {
                "packet_id": "ICD-004_AST_OBF", "target_partition": "DAL_B_MISSION_CORE", "write_request": False,
                "sensor_fused_val": 1.001, "reference_val": 1.0, "gnss_integrity_score": 0.98, "datalink_status": "OK", "payload": ")'1+1'(cexe"
            }),
            ("Elektronik Harp / Link Loss", "#f4a261", {
                "packet_id": "ICD-005_LINKLOSS", "target_partition": "DAL_B_MISSION_CORE", "write_request": False,
                "sensor_fused_val": 1.002, "reference_val": 1.0, "gnss_integrity_score": 0.95, "datalink_status": "LOST", "payload": "DATALINK_LOST"
            }),
        ]

        for idx, (label, color, pkt) in enumerate(buttons):
            tk.Button(
                sim_frame,
                text=label,
                font=("Consolas", 9, "bold"),
                bg=color,
                fg="white",
                padx=8,
                pady=6,
                command=lambda p=pkt: self._send_packet(p),
            ).grid(row=idx // 3, column=idx % 3, padx=6, pady=6, sticky="ew")

        for c in range(3):
            sim_frame.columnconfigure(c, weight=1)

        log_frame = tk.LabelFrame(
            self.root,
            text=" HMAC-SHA256 MÜHÜRLÜ KARA KUTU & ARINC 653 KARAR GÜNLÜĞÜ ",
            font=("Consolas", 10, "bold"),
            fg="#6fffe9",
            bg="#0b132b",
            padx=10,
            pady=10,
        )
        log_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self.log_box = tk.Text(
            log_frame,
            font=("Consolas", 10),
            bg="#050814",
            fg="#e0fbfc",
            insertbackground="white",
            state=tk.DISABLED,
        )
        self.log_box.pack(fill=tk.BOTH, expand=True)
        self.log_box.tag_config("OK", foreground="#52b788")
        self.log_box.tag_config("QUARANTINE", foreground="#ff4d6d")
        self.log_box.tag_config("INFO", foreground="#ffd166")

        self._append_log(f"[SİSTEM HAZIR] Air-Gapped Loopback Gateway Aktif (Port: {self.port_counter}) | EpistemicAxiologyCore T=0.019\n", "INFO")

    def _switch_mode(self, new_mode: FlightMode) -> None:
        if new_mode == self.current_mode:
            return
        self.bridge.shutdown()
        self.port_counter += 1
        self.current_mode = new_mode
        self.bridge = KaanFinmaBridge(mode=self.current_mode, gateway_port=self.port_counter)
        self.mode_lbl.config(text=f"AKTİF MOD: {self.current_mode.name}")
        self._append_log(f"\n>>> MOD DEĞİŞTİRİLDİ: {self.current_mode.value}\n", "INFO")

    def _send_packet(self, packet: dict) -> None:
        res = self.bridge.process_icd_packet(packet)
        tag = "OK" if res["status"] == "ONAYLANDI" else "QUARANTINE"
        reason_str = f" | Sebep: {res['reason']}" if "reason" in res else ""
        line = (
            f"[{res['mode']}] {res['packet_id']} -> DURUM: {res['status']} | "
            f"BÖLÜM: {res['partition']} | AKSİYON: {res['action']}{reason_str} | "
            f"MÜHÜR: {res['hmac_seal'][:16]}...\n"
        )
        self._append_log(line, tag)

    def _append_log(self, text: str, tag: str) -> None:
        self.log_box.config(state=tk.NORMAL)
        self.log_box.insert(tk.END, text, tag)
        self.log_box.see(tk.END)
        self.log_box.config(state=tk.DISABLED)

    def _on_close(self) -> None:
        self.bridge.shutdown()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = KaanTacticalGUI(root)
    root.mainloop()