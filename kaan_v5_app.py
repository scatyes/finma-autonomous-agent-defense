import tkinter as tk
from tkinter import ttk
from kaan_core_adapter import evaluate_and_seal
import kaan_tactical_gui as gui

DEFAULT_TRACE_KEY = b"kaan-finma-v5-local-seal"

def build_header_status():
    sample = {
        "raw_bus_word": 0x1234,
        "parity_ok": True,
        "confidence_milli": 990,
        "risk_milli": 9,
        "sensor_div_mdeg": 400,
        "door_ms": 1200,
        "aspect_mdeg": 12000,
        "band": 0,
        "base_rcs_milli": 100,
        "bay_delta_milli": 180,
        "emitter_leak_milli": 90,
        "emcon_active": True,
    }
    trace = evaluate_and_seal(sample, DEFAULT_TRACE_KEY)
    stages = " -> ".join(trace.passed_stages)
    return (
        f"{trace.decision.status} | mask=0x{trace.decision.stage_mask:02X} | "
        f"{stages} | hmac={trace.hmac_sha256[:12]} | RTOS+FDR=AKTIF"
    )

def main():
    root = tk.Tk()
    root.title("KAAN x FINMA Core v5.3 - RTOS Dual-Bus & FDR")
    root.geometry("980x640")
    bar = ttk.Label(root, text=build_header_status(), padding=(8, 6))
    bar.pack(fill="x")
    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True, padx=8, pady=8)
    results = gui.apply_v5_demo(nb)
    rtos_stat = results.get("RTOS Bus & FDR", "HAZIR")
    bar.config(text=f"{build_header_status()} | {rtos_stat}")
    root.mainloop()

if __name__ == "__main__":
    main()

