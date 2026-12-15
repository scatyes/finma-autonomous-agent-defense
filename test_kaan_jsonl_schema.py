import json, tempfile, unittest
from pathlib import Path
from kaan_havset_bridge import HavsetRcsInput
from kaan_kizilelma_wingman import (
    KizilelmaCoordinator,
    export_jsonl,
    verify_jsonl,
)
from kaan_swarm_failover_bridge import SwarmNodeState

EXPECTED_KEYS = {
    "fdr_seq",
    "effective_rcs_milli",
    "stage_mask",
    "selected_node_id",
    "selected_callsign",
    "failover_used",
    "mission_approved",
    "prev_seal",
    "seal_hex",
}


class TestKaanJsonlSchema(unittest.TestCase):
    def test_schema_keys_and_malformed_json_rejected(self):
        coord = KizilelmaCoordinator()
        step = coord.step(
            HavsetRcsInput(0, 0, 144, 0, 12, 990, 0),
            SwarmNodeState(1, "KIZILELMA-01", 992, 12, 720, 65),
            SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60),
        )
        with tempfile.TemporaryDirectory() as tmp:
            log_p = export_jsonl([step], Path(tmp) / "schema.jsonl")
            self.assertTrue(verify_jsonl(log_p))
            row = json.loads(log_p.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(set(row.keys()), EXPECTED_KEYS)
            self.assertEqual(row["stage_mask"], "1F")
            log_p.write_text("{broken-json\n", encoding="utf-8")
            with self.assertRaises(json.JSONDecodeError):
                verify_jsonl(log_p)


if __name__ == "__main__":
    unittest.main()
