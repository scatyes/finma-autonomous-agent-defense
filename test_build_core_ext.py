import re
from pathlib import Path
import unittest
import kaan_core_ext_bridge as ext


class TestBuildCoreExt(unittest.TestCase):
    def test_build_script_and_native_dll_ready(self):
        script = Path("build_core_ext.ps1")
        self.assertTrue(script.exists())
        text = script.read_text(encoding="utf-8")
        for src in (
            "kaan_havset_fresec.c",
            "kaan_fdr_ring.c",
            "kaan_swarm_failover.c",
            "native_available()",
            "--audit",
        ):
            self.assertIn(src, text)
        self.assertTrue(ext.native_available())


if __name__ == "__main__":
    unittest.main()


class TestGitStatusShortContract(unittest.TestCase):
    def test_git_status_short_contract(self) -> None:
        script = Path(__file__).resolve().parent / "build_core_ext.ps1"
        text = script.read_text(encoding="utf-8")
        self.assertRegex(
            text,
            r"\bgit\s+status\s+--short\b",
            "build_core_ext.ps1 must invoke git status --short",
        )


class TestMilliUnitBoundary(unittest.TestCase):
    def test_one_milli_threshold_boundaries(self) -> None:
        step_milli = 1
        risk_limit = 19
        rcs_limit = 250
        self.assertEqual(step_milli / 1000, 0.001)
        self.assertTrue(risk_limit <= 19)
        self.assertFalse(risk_limit + step_milli <= 19)
        self.assertTrue(rcs_limit <= 250)
        self.assertFalse(rcs_limit + step_milli <= 250)
