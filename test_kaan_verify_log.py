import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from kaan_havset_bridge import HavsetRcsInput
from kaan_kizilelma_wingman import KizilelmaCoordinator, export_jsonl
from kaan_swarm_failover_bridge import SwarmNodeState
SERIES_39 = [
  144, 149, 158, 413, 143, 142, 151, 149, 146, 144,
  148, 147, 149, 152, 147, 151, 147, 149, 149, 154,
  147, 153, 137, 141, 140, 138, 139, 138, 137, 141,
  140, 138, 141, 154, 137, 137, 140, 144, 286,
]
class TestKaanVerifyLogCli(unittest.TestCase):
  def test_cli_valid_strict_seq_tampered_and_missing(self):
    self.assertEqual(len(SERIES_39), 39)
    self.assertEqual(sum(SERIES_39), 6060)
    coord = KizilelmaCoordinator()
    anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
    steps = [
      coord.step(
        HavsetRcsInput(0, 0, v, 0, 12, 990, 0),
        SwarmNodeState(1, "KIZILELMA-01", 992, 12, v, 55),
        anka,
      )
      for v in SERIES_39
    ]
    self.assertFalse(steps[-1].mission_approved)
    self.assertEqual(steps[-1].rcs.reason_code, 3)
    self.assertTrue(steps[-1].dispatch.failover_used)
    with tempfile.TemporaryDirectory() as tmp:
      log_file = export_jsonl(steps, Path(tmp) / "sortie_39.jsonl")
      ok = subprocess.run(
        [sys.executable, "kaan_verify_log.py", "--strict-seq", str(log_file)],
        capture_output=True, text=True, check=False,
      )
      self.assertEqual(ok.returncode, 0)
      self.assertEqual(json.loads(ok.stdout)["records"], 39)
      bad_seq = log_file.read_text(encoding="utf-8").replace(
        "\"fdr_seq\":2", "\"fdr_seq\":9", 1,
      )
      log_file.write_text(bad_seq, encoding="utf-8")
      bad = subprocess.run(
        [sys.executable, "kaan_verify_log.py", "--strict-seq", str(log_file)],
        capture_output=True, text=True, check=False,
      )
      self.assertEqual(bad.returncode, 1)
      miss = subprocess.run(
        [sys.executable, "kaan_verify_log.py", str(Path(tmp) / "none.jsonl")],
        capture_output=True, text=True, check=False,
      )
      self.assertEqual(miss.returncode, 2)
if __name__ == "__main__":
  unittest.main()
