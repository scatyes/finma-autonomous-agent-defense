import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from kaan_havset_bridge import HavsetRcsInput
from kaan_kizilelma_wingman import (
    KizilelmaCoordinator,
    export_jsonl,
    verify_step_chain,
)
from kaan_swarm_failover_bridge import SwarmNodeState

SERIES_39 = [
    144, 149, 158, 413, 143, 142, 151, 149, 146, 144,
    148, 147, 149, 152, 147, 151, 147, 149, 149, 154,
    147, 153, 137, 141, 140, 138, 139, 138, 137, 141,
    140, 138, 141, 154, 137, 137, 140, 144, 286,
]
SERIES_38 = SERIES_39
MIN_MILLI = 0
MAX_MILLI = 1000


def load_series_file(path: str | Path = "series_milli.txt") -> list[int]:
    target = Path(path)
    if not target.exists():
        return list(SERIES_39)
    vals = [int(tok) for tok in target.read_text(encoding="utf-8").split()]
    if not vals:
        raise ValueError("series file is empty")
    for v in vals:
        if v < MIN_MILLI or v > MAX_MILLI:
            raise ValueError(f"sample out of range: {v}")
    return vals


class KizilelmaWingmanTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.coord = KizilelmaCoordinator()
        self.last_steps = []
        self.summary_var = tk.StringVar(value="HAZIR")
        self.detail_var = tk.StringVar(value="PRI=0 FOVER=0")
        self.seal_var = tk.StringVar(value="SEAL=00000000 CHAIN=NONE")
        ttk.Label(self, text="KIZILELMA-01 / ANKA-3-02 Kol Yonetimi").pack(anchor="w")
        ttk.Button(self, text="Seri Kosusu", command=self.run_series).pack(anchor="w")
        ttk.Button(
            self,
            text="JSON Rapor Kaydet",
            command=lambda: self.export_json("series_39_report.json"),
        ).pack(anchor="w")
        ttk.Button(
            self,
            text="JSONL Gunluk Kaydet",
            command=lambda: self.export_jsonl_log("sortie_39.jsonl"),
        ).pack(anchor="w")
        ttk.Label(self, textvariable=self.summary_var).pack(anchor="w")
        ttk.Label(self, textvariable=self.detail_var).pack(anchor="w")
        ttk.Label(self, textvariable=self.seal_var).pack(anchor="w")

    def run_series(self, series_path: str | Path | None = None) -> dict:
        self.coord.reset()
        values = load_series_file(series_path) if series_path is not None else load_series_file()
        approved = 0
        primary = 0
        failover = 0
        anka = SwarmNodeState(2, "ANKA-3-02", 990, 14, 700, 60)
        steps = []
        for val in values:
            rcs_in = HavsetRcsInput(0, 0, val, 0, 12, 990, 0)
            kizilelma = SwarmNodeState(1, "KIZILELMA-01", 992, 12, val, 55)
            step = self.coord.step(rcs_in, kizilelma, anka)
            steps.append(step)
            if step.mission_approved:
                approved += 1
            if step.dispatch.failover_used:
                failover += 1
            elif step.dispatch.approved:
                primary += 1
        self.last_steps = steps
        rejected = len(values) - approved
        last_seq = steps[-1].fdr_seq if steps else 0
        final_seal = steps[-1].seal_hex if steps else "00000000"
        chain_valid = verify_step_chain(steps)
        report = {
            "count": len(values),
            "approved": approved,
            "rejected": rejected,
            "primary": primary,
            "failover": failover,
            "last_seq": last_seq,
            "final_seal": final_seal,
            "chain_valid": chain_valid,
        }
        self.summary_var.set(f"OK={approved} RED={rejected} SEQ={last_seq}")
        self.detail_var.set(f"PRI={primary} FOVER={failover}")
        self.seal_var.set(f"SEAL={final_seal} CHAIN={chain_valid}")
        return report

    def export_json(self, out_path: str | Path, series_path: str | Path | None = None) -> Path:
        rep = self.run_series(series_path=series_path)
        target = Path(out_path)
        target.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
        return target

    def export_jsonl_log(self, out_path: str | Path, series_path: str | Path | None = None) -> Path:
        self.run_series(series_path=series_path)
        return export_jsonl(self.last_steps, out_path)
