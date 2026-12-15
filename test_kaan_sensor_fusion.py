import unittest
import tkinter as tk
from tkinter import ttk
from kaan_sensor_fusion_bridge import (
    KaanSensorFusionBridge,
    FUSION_OK,
    FUSION_ERR_SPOOF_RISK,
)
from kaan_sensor_fusion_tab import SensorFusionTab

class TestKaanSensorFusion(unittest.TestCase):
    def setUp(self):
        self.bridge = KaanSensorFusionBridge()

    def test_emcon_passive_fusion_approved(self):
        murad = {'valid': True, 'az_mdeg': 18000, 'el_mdeg': 1000, 'conf_milli': 990}
        karat = {'valid': True, 'az_mdeg': 12000, 'el_mdeg': 2500, 'conf_milli': 992}
        toygun = {'valid': True, 'az_mdeg': 12010, 'el_mdeg': 2490, 'conf_milli': 990}
        res = self.bridge.fuse(True, murad, karat, toygun)
        self.assertEqual(res['rc'], FUSION_OK)
        self.assertTrue(res['passive_only'])
        self.assertTrue(res['finma_approved'])
        self.assertEqual(res['active_sources'], 2)

    def test_active_passive_spoof_rejected(self):
        murad = {'valid': True, 'az_mdeg': 16500, 'el_mdeg': 2500, 'conf_milli': 990}
        karat = {'valid': True, 'az_mdeg': 12000, 'el_mdeg': 2500, 'conf_milli': 992}
        toygun = {'valid': True, 'az_mdeg': 12010, 'el_mdeg': 2505, 'conf_milli': 991}
        res = self.bridge.fuse(False, murad, karat, toygun)
        self.assertEqual(res['rc'], FUSION_ERR_SPOOF_RISK)
        self.assertFalse(res['finma_approved'])

    def test_fusion_gui_tab(self):
        root = tk.Tk()
        root.withdraw()
        nb = ttk.Notebook(root)
        tab = SensorFusionTab(nb, bridge=self.bridge)
        nb.add(tab, text='Sensor Fuzyon')
        self.assertIn('FINMA:', tab.out_label.cget('text'))
        root.destroy()

if __name__ == '__main__':
    unittest.main(verbosity=2)
