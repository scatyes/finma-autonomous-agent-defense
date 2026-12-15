import unittest
import tkinter as tk
from tkinter import ttk
from kaan_tulgar_bridge import KaanTulgarBridge, HMD_OK, HMD_ERR_OUT_OF_FOV, SYM_VERIFIED_THREAT, SYM_SPOOF_ALERT
from kaan_tulgar_tab import TulgarHmdTab
class TestKaanTulgarHmd(unittest.TestCase):
    def setUp(self):
        self.bridge = KaanTulgarBridge()
    def test_verified_threat_cue(self):
        r = self.bridge.filter_cue({'track_id': 101, 'rel_az_mdeg': 2500, 'rel_el_mdeg': 1000, 'hostile': True, 'threat_level': 4, 'trust_milli': 994, 'risk_milli': 6})
        self.assertEqual(r['rc'], HMD_OK)
        self.assertEqual(r['symbology'], SYM_VERIFIED_THREAT)
        self.assertTrue(r['finma_verified'])
    def test_spoof_track_flagged(self):
        r = self.bridge.filter_cue({'track_id': 202, 'rel_az_mdeg': 1200, 'rel_el_mdeg': -500, 'hostile': True, 'threat_level': 4, 'trust_milli': 700, 'risk_milli': 300})
        self.assertEqual(r['symbology'], SYM_SPOOF_ALERT)
        self.assertFalse(r['finma_verified'])
    def test_out_of_fov_suppressed(self):
        r = self.bridge.filter_cue({'track_id': 303, 'rel_az_mdeg': 25000, 'rel_el_mdeg': 0, 'hostile': True, 'threat_level': 2, 'trust_milli': 995, 'risk_milli': 5})
        self.assertEqual(r['rc'], HMD_ERR_OUT_OF_FOV)
    def test_tulgar_gui_tab(self):
        root = tk.Tk()
        root.withdraw()
        nb = ttk.Notebook(root)
        tab = TulgarHmdTab(nb, bridge=self.bridge)
        nb.add(tab, text='TULGAR HMD')
        self.assertIn('Sembol:', tab.out_label.cget('text'))
        root.destroy()
if __name__ == '__main__':
    unittest.main(verbosity=2)
