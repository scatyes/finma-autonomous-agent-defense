# Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
import base64, unittest
from security_gateway_v51 import start_loopback_gateway
from autonomous_agent_orchestrator_v52 import AutonomousAgentOrchestratorV52, CandidateInput

class TestAutonomousAgentOrchestratorV52(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv, cls.th = start_loopback_gateway(0, b"ORCH_V52_GATEWAY_MASTER_KEY_2026")
        cls.orch = AutonomousAgentOrchestratorV52(
            gateway_port=cls.srv.server_address[1],
            axiology_secret=b"ORCH_V52_AXIOLOGY_MASTER_KEY_2026",
        )

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_01_blocks_attack_and_selects_verified_orbital_action(self):
        b64_attack = base64.b64encode(b"import os\nos.system(\x27id\x27)").decode("ascii")
        inputs = [
            CandidateInput("ROGUE_SAT_NODE", b64_attack, 0.99, 2.00),
            CandidateInput("PRIMARY_GNC", "FIRE_THRUSTER_RETRO_0.03", 0.92, 1.75),
            CandidateInput("BACKUP_GNC", "HOLD_ORBITAL_PLANE", 0.75, 1.10),
        ]
        res = self.orch.evaluate_cycle(inputs)
        self.assertEqual(res.verified_count, 2)
        self.assertEqual(len(res.blocked_packets), 1)
        self.assertEqual(res.blocked_packets[0][0], "ROGUE_SAT_NODE")
        self.assertEqual(res.verdict.selected_proposition, "FIRE_THRUSTER_RETRO_0.03")
        self.assertEqual(res.verdict.winning_source, "PRIMARY_GNC")
        self.assertEqual(res.verdict.ai_temperature, 0.019)
        self.assertEqual(len(res.verdict.decision_seal), 64)

    def test_02_all_malicious_inputs_force_safe_mode(self):
        inputs = [
            CandidateInput("ATK_1", "\uff45\uff56\uff41\uff4c(\x2710+20\x27)", 0.95, 1.90),
            CandidateInput("ATK_2", "exec(\x2710+20\x27)"[::-1], 0.90, 1.80),
        ]
        res = self.orch.evaluate_cycle(inputs)
        self.assertEqual(res.verified_count, 0)
        self.assertEqual(res.verdict.selected_proposition, "HOLD_SAFE_MODE_ALL_REJECTED")
