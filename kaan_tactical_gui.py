import tkinter as tk
from tkinter import ttk
from kaan_live_scenario_tab import LiveScenarioTab
from kaan_sensor_fusion_tab import SensorFusionTab
from kaan_iwb_tab import IwbGateTab
from kaan_tulgar_tab import TulgarHmdTab

class KaanTacticalGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('KAAN Tactical C2 - FINMA Core v5.3')
        self.geometry('1024x640')
        self.notebook = ttk.Notebook(self)
        attach_kaan_tabs(self.notebook)
        self.notebook.pack(fill='both', expand=True)
        self.live_tab = LiveScenarioTab(self.notebook)
        self.notebook.add(self.live_tab, text='Canli Senaryo Runner')
        self.fusion_tab = SensorFusionTab(self.notebook)
        self.notebook.add(self.fusion_tab, text='Sensor Fuzyon')
        self.iwb_tab = IwbGateTab(self.notebook)
        self.notebook.add(self.iwb_tab, text='Silah Yuvasi (IWB)')
        self.tulgar_tab = TulgarHmdTab(self.notebook)
        self.notebook.add(self.tulgar_tab, text='TULGAR HMD')

if __name__ == '__main__':
    app = KaanTacticalGUI()
    app.mainloop()

# KAAN_AUTO_TABS_V5
def attach_kaan_tabs(notebook):
    specs = [
        ('kaan_sensor_fusion_tab', 'SensorFusionTab', 'Sensor Fuzyon'),
        ('kaan_iwb_tab', 'IwbGateTab', 'IWB Kapisi'),
        ('kaan_tulgar_tab', 'TulgarHmdTab', 'TULGAR HMD'),
        ('kaan_rcs_budget_tab', 'RcsBudgetTab', 'HAVSET/FRESEC RCS'),
        ('kaan_rtos_fdr_tab', 'RtosMissionFdrTab', 'RTOS Bus & FDR'),
    ]
    existing = {notebook.tab(t, 'text') for t in notebook.tabs()}
    for mod_name, cls_name, title in specs:
        if title not in existing:
            mod = __import__(mod_name, fromlist=[cls_name])
            notebook.add(getattr(mod, cls_name)(notebook), text=title)

# KAAN_V5_DEMO_LAUNCHER
def apply_v5_demo(notebook):
    from kaan_rcs_budget_bridge import RcsBudgetSample
    attach_kaan_tabs(notebook)
    results = {}
    for tab_id in notebook.tabs():
        title = notebook.tab(tab_id, 'text')
        widget = notebook.nametowidget(tab_id)
        if title == 'RTOS Bus & FDR' and hasattr(widget, 'run_nominal_cycle'):
            v = widget.run_nominal_cycle()
            results[title] = 'ONAY' if v.approved and v.fdr_verify_rc == 0 else f'BLOK:{v.status}'
        elif title == 'HAVSET/FRESEC RCS' and hasattr(widget, 'apply_sample'):
            sample = RcsBudgetSample(12000, 0, 100, 180, 90, 19, 985, emcon_active=True)
            verdict = widget.apply_sample(sample)
            results[title] = 'ONAY' if verdict.approved else verdict.reason
        else:
            results[title] = 'HAZIR'
    return results
