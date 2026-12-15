from dataclasses import dataclass
from kaan_havset_bridge import HavsetRcsInput, HavsetRcsResult, eval_havset_rcs

KAAN_FDR_CAPACITY = 64

@dataclass(frozen=True)
class FdrRecord:
    seq: int
    effective_rcs_milli: int
    approved: bool
    reason_code: int
    band: int

class FdrRingBuffer:
    def __init__(self, capacity: int = KAAN_FDR_CAPACITY):
        self.capacity = capacity
        self._slots: list[FdrRecord | None] = [None] * capacity
        self.head = 0
        self.count = 0
        self.next_seq = 1

    def push_result(self, res: HavsetRcsResult, band: int) -> FdrRecord:
        rec = FdrRecord(
            seq=self.next_seq,
            effective_rcs_milli=res.effective_rcs_milli,
            approved=res.approved,
            reason_code=res.reason_code,
            band=band,
        )
        self._slots[self.head] = rec
        self.next_seq += 1
        self.head = (self.head + 1) % self.capacity
        if self.count < self.capacity:
            self.count += 1
        return rec

    def eval_and_log(self, inp: HavsetRcsInput) -> tuple[HavsetRcsResult, FdrRecord]:
        res = eval_havset_rcs(inp)
        rec = self.push_result(res, inp.band)
        return res, rec

    def latest(self) -> FdrRecord | None:
        if self.count == 0:
            return None
        idx = self.capacity - 1 if self.head == 0 else self.head - 1
        return self._slots[idx]

    def ordered(self) -> list[FdrRecord]:
        if self.count == 0:
            return []
        start = 0 if self.count < self.capacity else self.head
        items: list[FdrRecord] = []
        for offset in range(self.count):
            rec = self._slots[(start + offset) % self.capacity]
            if rec is not None:
                items.append(rec)
        return items
