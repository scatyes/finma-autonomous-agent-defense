import tkinter as tk
from tkinter import ttk
import kaan_tactical_gui as gui

def main():
    root = tk.Tk()
    root.title("KAAN x FINMA Core v5.3")
    root.geometry("920x560")
    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True, padx=8, pady=8)
    gui.apply_v5_demo(nb)
    root.mainloop()

if __name__ == "__main__":
    main()
