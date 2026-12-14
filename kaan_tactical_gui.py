import tkinter as tk
from tkinter import ttk
from kaan_live_scenario_tab import LiveScenarioTab

class KaanTacticalGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('KAAN Tactical C2 - FINMA Core v5.3')
        self.geometry('1024x640')
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True)
        self.live_tab = LiveScenarioTab(self.notebook)
        self.notebook.add(self.live_tab, text='Canli Senaryo Runner')

if __name__ == '__main__':
    app = KaanTacticalGUI()
    app.mainloop()
