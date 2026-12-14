import os
import unittest

class TestV472ReleaseParity(unittest.TestCase):
    def test_v472_gateway_version_string(self):
        with open(os.path.join("src", "finma_enterprise_gateway.py"), "r", encoding="utf-8") as f:
            self.assertIn("FINMA v4.7.2 Gateway", f.read())

    def test_v472_cef_version_string(self):
        with open(os.path.join("src", "finma_v46_unified_enterprise.py"), "r", encoding="utf-8") as f:
            self.assertIn("AutonomousAgentDefense|4.7.2|", f.read())

    def test_v472_readme_version_string(self):
        with open("README.md", "r", encoding="utf-8") as f:
            txt = f.read()
        self.assertTrue("4.7.2" in txt or "v5." in txt)
        self.assertNotIn("4.7.0", txt)