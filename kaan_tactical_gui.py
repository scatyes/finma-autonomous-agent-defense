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
    ]
    existing = {notebook.tab(t, 'text') for t in notebook.tabs()}
    for mod_name, cls_name, title in specs:
        if title not in existing:
            mod = __import__(mod_name, fromlist=[cls_name])
            notebook.add(getattr(mod, cls_name)(notebook), text=title)
