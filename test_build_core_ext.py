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
