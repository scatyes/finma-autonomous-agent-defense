"""
KAAN x FINMA Core v5.3 - Live Tactical GUI Scenario Engine
Connects MIL-STD-1553B Bus Decoder + Wingman Swarm Coordinator for GUI Display
Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
"""

from dataclasses import asdict
from typing import Dict, Any, List

from kaan_integration.kaan_mission_orchestrator import KaanMissionOrchestrator
from kaan_integration.wingman_swarm_coordinator import Wingmaninode


class KaanLiveScenarioRunner:
    """Provides deterministic live bus + swarm scenarios for kaan_tactical_gui.py."""

    def __init__(self) -> None:
        self.orch = KaanMissionOrchestrator()

    def run_all_tactical_scenarios(self) -> List[Dict[str, Any]]:
        trusted_fleet = [
            Wingmaninode("KIZILELMA-01", "SEAD_SUPPRESSION", 86.0, 92.0, 0.97, 0.996),
            Wingmaninode("ANKA-3-02", "ISR_RECON", 91.0, 100.0, 0.99, 0.997),
        ]
        compromised_fleet = [
            Wingmaninode("SPOOFED-03", "SEAD_SUPPRESSION", 100.0, 100.0, 0.99, 0.720),
        ]
        cmd_ok = (4 << 11) | (1 << 10) | (8 << 5) | 1
        status_ok = 4 << 11

        s1 = self.orch.process_mil1553_threat_to_swarm(
            [cmd_ok, 0x4A2B, status_ok],
            "SCEN-1-NORMAL",
            "SEAD_SUPPRESSION",
            "SECTOR-EAST",
            trusted_fleet,
        )
        s2 = self.orch.process_mil1553_threat_to_swarm(
            [cmd_ok, 0xADDE, status_ok],
            "SCEN-2-BUS-INJECT",
            "SEAD_SUPPRESSION",
            "SECTOR-EAST",
            trusted_fleet,
        )
        s3 = self.orch.process_mil1553_threat_to_swarm(
            [cmd_ok, 0x4A2B, status_ok],
            "SCEN-3-SWARM-SPOOF",
            "SEAD_SUPPRESSION",
            "SECTOR-EAST",
            compromised_fleet,
        )
        return [
            {"scenario": "SCEN-1-NORMAL", "result": asdict(s1)},
            {"scenario": "SCEN-2-BUS-INJECT", "result": asdict(s2)},
            {"scenario": "SCEN-3-SWARM-SPOOF", "result": asdict(s3)},
        ]