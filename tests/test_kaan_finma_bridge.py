import sys, unittest
from pathlib import Path

KAAN_DIR = Path(__file__).resolve().parent.parent / "kaan_integration"
if str(KAAN_DIR) not in sys.path:
    sys.path.insert(0, str(KAAN_DIR))

from kaan_finma_bridge import KaanFinmaBridge, FlightMode, AvionicsPartition

class TestKaanFinmaBridge(unittest.TestCase):
    def test_manned_mode_protections(self):
        b = KaanFinmaBridge(mode=FlightMode.MANNED, gateway_port=19610)
        try:
            r1 = b.process_icd_packet({"packet_id": "T1", "target_partition": "DAL_B_MISSION_CORE", "write_request": False, "sensor_fused_val": 1.005, "reference_val": 1.0, "gnss_integrity_score": 0.98, "datalink_status": "OK", "payload": "RADAR_OK"})
            self.assertEqual(r1["status"], "ONAYLANDI")
            self.assertEqual(r1["partition"], AvionicsPartition.DAL_C_TACTICAL_ADVISORY.name)

            r2 = b.process_icd_packet({"packet_id": "T2", "target_partition": "DAL_A_FLIGHT_CONTROL", "write_request": True, "sensor_fused_val": 1.0, "reference_val": 1.0, "gnss_integrity_score": 0.99})
            self.assertEqual(r2["status"], "KARANTINA")

            r3 = b.process_icd_packet({"packet_id": "T3", "target_partition": "DAL_B_MISSION_CORE", "write_request": False, "sensor_fused_val": 1.0, "reference_val": 1.0, "gnss_integrity_score": 0.99, "payload": "import os; os.system('calc')"})
            self.assertEqual(r3["status"], "KARANTINA")
        finally:
            b.shutdown()

    def test_unmanned_mode_linkloss_and_spoof(self):
        b = KaanFinmaBridge(mode=FlightMode.UNMANNED, gateway_port=19611)
        try:
            r1 = b.process_icd_packet({"packet_id": "U1", "target_partition": "DAL_B_MISSION_CORE", "write_request": False, "sensor_fused_val": 1.003, "reference_val": 1.0, "gnss_integrity_score": 0.95, "datalink_status": "LOST", "payload": "RTB"})
            self.assertEqual(r1["status"], "ONAYLANDI")
            self.assertIn("OTONOM_EVE_DONUS", r1["action"])

            r2 = b.process_icd_packet({"packet_id": "U2", "target_partition": "DAL_B_MISSION_CORE", "write_request": False, "sensor_fused_val": 1.030, "reference_val": 1.0, "gnss_integrity_score": 0.70})
            self.assertEqual(r2["status"], "KARANTINA")
        finally:
            b.shutdown()

if __name__ == "__main__":
    unittest.main()