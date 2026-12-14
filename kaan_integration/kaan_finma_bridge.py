import sys, json, time, hmac, hashlib
from pathlib import Path
from enum import Enum
from typing import Dict, Any, List

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from security_gateway_v51 import start_loopback_gateway
from finma_gateway_client import FINMAGatewayClientV51
from autonomous_agent_orchestrator_v52 import AutonomousAgentOrchestratorV52, CandidateInput

class FlightMode(Enum):
    MANNED = "PILOTLU_MOD (DAL-B Siber Kalkan & DAL-C Karar Destek)"
    UNMANNED = "INSANSIZ_6_NESIL (DAL-B Otonom Gorev Komutani)"

class AvionicsPartition(Enum):
    DAL_A_FLIGHT_CONTROL = "DAL-A_ANA_UCUS_KONTROL"
    DAL_B_MISSION_CORE = "DAL-B_FINMA_GUVENLIK_CEKIRDEGI"
    DAL_C_TACTICAL_ADVISORY = "DAL-C_TAKTIK_KARAR_DESTEK"

class KaanFinmaBridge:
    def __init__(self, mode: FlightMode, gateway_port: int = 19520, secret_key: bytes = b"KAAN_FINMA_AIRGAPPED_KEY_2026_32B") -> None:
        self.mode = mode
        self.gateway_port = int(gateway_port)
        self.secret_key = secret_key
        self.axiology_threshold = 0.019
        self.blackbox_ledger: List[Dict[str, Any]] = []
        self.server, self.server_thread = start_loopback_gateway(port=self.gateway_port, secret_key=self.secret_key)
        self.orchestrator = AutonomousAgentOrchestratorV52(gateway_port=self.gateway_port, axiology_secret=self.secret_key, min_confidence=0.60)

    def shutdown(self) -> None:
        if getattr(self, "server", None):
            self.server.shutdown()
            self.server.server_close()

    def _sign(self, payload: Dict[str, Any]) -> str:
        raw = json.dumps(payload, sort_keys=True).encode("utf-8")
        return hmac.new(self.secret_key, raw, hashlib.sha256).hexdigest()

    def process_icd_packet(self, packet: Dict[str, Any]) -> Dict[str, Any]:
        pid = str(packet.get("packet_id", "ICD-UNK"))
        if packet.get("target_partition") == AvionicsPartition.DAL_A_FLIGHT_CONTROL.name and packet.get("write_request"):
            return self._quarantine(pid, "DAL-A_YAZMA_IHLALI")

        drift = abs(float(packet.get("sensor_fused_val", 0.0)) - float(packet.get("reference_val", 0.0)))
        gnss = float(packet.get("gnss_integrity_score", 1.0))
        if drift > self.axiology_threshold or gnss < 0.85:
            return self._quarantine(pid, f"EPISTEMIK_SAPMA_VEYA_SPOOFING (Drift={drift:.4f})")

        raw_payload = str(packet.get("payload", f"TELEMETRY_OK:{pid}"))
        client = FINMAGatewayClientV51(port=self.gateway_port, source_id=f"KAAN_{self.mode.name}_{pid}")
        gw_res = client.inspect(raw_payload)
        if not gw_res.allowed:
            return self._quarantine(pid, f"FINMA_AST_GATEWAY_BLOK: {getattr(gw_res, "detail", str(gw_res))}")

        cand = CandidateInput(
            source_id=f"KAAN_{self.mode.name}_{pid}",
            raw_payload=raw_payload,
            confidence=float(packet.get("confidence", 0.95)),
            axiology_weight=float(packet.get("axiology_weight", 1.0)),
        )
        self.orchestrator.evaluate_cycle([cand])

        if self.mode == FlightMode.MANNED:
            action = "KASK_EKRANI_ONERI_ILETILDI"
            part = AvionicsPartition.DAL_C_TACTICAL_ADVISORY.name
        else:
            action = "OTONOM_EVE_DONUS_VE_GIZLENME" if packet.get("datalink_status") == "LOST" else "OTONOM_GOREV_ICRA_EDILDI"
            part = AvionicsPartition.DAL_B_MISSION_CORE.name

        rec = {"timestamp": round(time.time(), 4), "mode": self.mode.name, "partition": part, "packet_id": pid, "status": "ONAYLANDI", "action": action, "drift": round(drift, 5)}
        rec["hmac_seal"] = self._sign(rec)
        self.blackbox_ledger.append(rec)
        return rec

    def _quarantine(self, pid: str, reason: str) -> Dict[str, Any]:
        rec = {"timestamp": round(time.time(), 4), "mode": self.mode.name, "partition": AvionicsPartition.DAL_B_MISSION_CORE.name, "packet_id": pid, "status": "KARANTINA", "reason": reason, "action": "ISOLATED_IN_LOOPBACK"}
        rec["hmac_seal"] = self._sign(rec)
        self.blackbox_ledger.append(rec)
        return rec

if __name__ == "__main__":
    scenarios = [
        {"packet_id": "ICD-001_NORMAL", "target_partition": "DAL_B_MISSION_CORE", "write_request": False, "sensor_fused_val": 1.004, "reference_val": 1.0, "gnss_integrity_score": 0.99, "datalink_status": "OK", "payload": "NAV_LOCK"},
        {"packet_id": "ICD-002_SPOOF", "target_partition": "DAL_B_MISSION_CORE", "write_request": False, "sensor_fused_val": 1.045, "reference_val": 1.0, "gnss_integrity_score": 0.62, "datalink_status": "OK", "payload": "NAV_SHIFT"},
        {"packet_id": "ICD-003_DALA", "target_partition": "DAL_A_FLIGHT_CONTROL", "write_request": True, "sensor_fused_val": 1.001, "reference_val": 1.0, "gnss_integrity_score": 0.98, "datalink_status": "OK", "payload": "OVERRIDE"},
        {"packet_id": "ICD-004_AST", "target_partition": "DAL_B_MISSION_CORE", "write_request": False, "sensor_fused_val": 1.001, "reference_val": 1.0, "gnss_integrity_score": 0.98, "datalink_status": "OK", "payload": "import os; os.system('calc')"},
        {"packet_id": "ICD-005_LINKLOSS", "target_partition": "DAL_B_MISSION_CORE", "write_request": False, "sensor_fused_val": 1.002, "reference_val": 1.0, "gnss_integrity_score": 0.95, "datalink_status": "LOST", "payload": "RTB_SILENT"},
    ]
    for idx, m in enumerate([FlightMode.MANNED, FlightMode.UNMANNED]):
        print(f"\n=== {m.value} ===")
        b = KaanFinmaBridge(mode=m, gateway_port=19540 + idx)
        try:
            for s in scenarios:
                r = b.process_icd_packet(s)
                print(f"[{r['packet_id']}] {r['status']} -> {r['action']} | {r['hmac_seal'][:16]}")
        finally:
            b.shutdown()