import unittest
from kaan_integration.kaan_swarm_bus_scenarios import KaanLiveScenarioRunner


class TestKaanLiveScenarioRunner(unittest.TestCase):
    def test_three_tactical_scenarios_deterministic_outcomes(self) -> None:
        runner = KaanLiveScenarioRunner()
        outcomes = runner.run_all_tactical_scenarios()
        self.assertEqual(len(outcomes), 3)
        self.assertTrue(outcomes[0]["result"]["pipeline_approved"])
        self.assertFalse(outcomes[1]["result"]["pipeline_approved"])
        self.assertFalse(outcomes[2]["result"]["pipeline_approved"])


if __name__ == "__main__":
    unittest.main()