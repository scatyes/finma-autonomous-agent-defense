import importlib, json, sys, tempfile
from pathlib import Path
import tkinter as tk
from tkinter import ttk
import kaan_core_ext_bridge as ext
from kaan_kizilelma_tab import KizilelmaWingmanTab, load_series_file
from kaan_verify_log import audit_jsonl

TAB_SPECS = [
    ("Canli Senaryo", "kaan_live_scenario_tab", "LiveScenarioTab"),
    ("Sensor Fuzyon", "kaan_sensor_fusion_tab", "SensorFusionTab"),
    ("IWB Kapisi", "kaan_iwb_tab", "IwbTab"),
    ("TULGAR HMD", "kaan_tulgar_tab", "TulgarTab"),
    ("HAVSET / FRESEC", "kaan_havset_tab", "HavsetFresecTab"),
    ("KIZILELMA Kol", "kaan_kizilelma_tab", "KizilelmaWingmanTab"),
]


def attach_tabs(notebook: ttk.Notebook) -> list[str]:
    loaded: list[str] = []
    for title, mod_name, cls_name in TAB_SPECS:
        try:
            mod = importlib.import_module(mod_name)
            cls = getattr(mod, cls_name)
            tab = cls(notebook)
            notebook.add(tab, text=title)
            loaded.append(title)
        except Exception:
            continue
    return loaded


def run_audit() -> tuple[int, dict]:
    series_vals = load_series_file()
    root = tk.Tk()
    root.withdraw()
    try:
        nb = ttk.Notebook(root)
        loaded = attach_tabs(nb)
        tab = KizilelmaWingmanTab(nb)
        with tempfile.TemporaryDirectory() as tmp:
            log_p = tab.export_jsonl_log(Path(tmp) / "audit_39.jsonl")
            code, rep = audit_jsonl(log_p, strict_seq=True)
    finally:
        root.destroy()
    return code, {
        "native_dll": ext.native_available(),
        "series_count": len(series_vals),
        "loaded_tabs": loaded,
        "log_audit": rep,
    }


def main() -> None:
    if "--audit" in sys.argv:
        code, payload = run_audit()
        print(json.dumps(payload))
        raise SystemExit(code)
    root = tk.Tk()
    root.title("KAAN x FINMA Core v5.3")
    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True)
    loaded = attach_tabs(nb)
    if "--smoke" in sys.argv:
        print("LOADED_TABS:", loaded)
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
