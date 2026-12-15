import unittest
import tkinter as tk
from tkinter import ttk
from kaan_iwb_bridge import (
    KaanIwbBridge, IWB_OK, IWB_ERR_RCS_BUDGET, WPN_GOKDOGAN, WPN_SOM_J
)
from kaan_iwb_tab import IwbGateTab

class TestKaanIwbGate(unittest.TestCase):
    def setUp(self):
        self.bridge = KaanIwbBridge()

    def test_nominal_release_approved(self):
        cmd = {'bay_id': 1, 'weapon': WPN_GOKDOGAN, 'loaded': True,
               'target_locked': True, 'trust_milli': 993, 'risk_milli': 7,
               'door_open_ms': 1200, 'rcs_delta_milli': 180}
        res = self.bridge.evaluate(cmd)
        self.assertEqual(res['rc'], IWB_OK)
        self.assertTrue(res['open_door'])
        self.assertTrue(res['release_weapon'])

    def test_rcs_budget_blocks_door(self):
        cmd = {'bay_id': 2, 'weapon': WPN_SOM_J, 'loaded': True,
               'target_locked': True, 'trust_milli': 995, 'risk_milli': 5,
               'door_open_ms': 2300, 'rcs_delta_milli': 320}
        res = self.bridge.evaluate(cmd)
        self.assertEqual(res['rc'], IWB_ERR_RCS_BUDGET)
        self.assertFalse(res['open_door'])

    def test_iwb_gui_tab(self):
        root = tk.Tk()
        root.withdraw()
        nb = ttk.Notebook(root)
        tab = IwbGateTab(nb, bridge=self.bridge)
        nb.add(tab, text='Silah Yuvasi')
        self.assertIn('FINMA:', tab.out_label.cget('text'))
        root.destroy()

if __name__ == '__main__':
    unittest.main(verbosity=2)
