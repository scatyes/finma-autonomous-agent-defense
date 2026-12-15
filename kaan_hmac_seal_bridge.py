from dataclasses import dataclass

FNV_OFFSET = 2166136261
FNV_PRIME = 16777619
U32_MASK = 0xFFFFFFFF

@dataclass(frozen=True)
class SealFrame:
    seq: int
    value_milli: int
    approved: bool
    reason_code: int
    tag: int

def _mix_u32(acc: int, val: int) -> int:
    h = acc & U32_MASK
    v = val & U32_MASK
    for shift in (0, 8, 16, 24):
        h = ((h ^ ((v >> shift) & 0xFF)) * FNV_PRIME) & U32_MASK
    return h

def compute_seal_tag(key: int, seq: int, value_milli: int, approved: bool, reason_code: int) -> int:
    h = FNV_OFFSET
    h = _mix_u32(h, (key ^ 0x36363636) & U32_MASK)
    h = _mix_u32(h, seq)
    h = _mix_u32(h, value_milli)
    h = _mix_u32(h, ((1 if approved else 0) << 8) | (reason_code & 0xFF))
    h = _mix_u32(h, (key ^ 0x5C5C5C5C) & U32_MASK)
    return h

def make_seal_frame(key: int, seq: int, value_milli: int, approved: bool, reason_code: int) -> SealFrame:
    tag = compute_seal_tag(key, seq, value_milli, approved, reason_code)
    return SealFrame(seq, value_milli, bool(approved), reason_code & 0xFF, tag)

def verify_seal_frame(key: int, frame: SealFrame) -> bool:
    expected = compute_seal_tag(key, frame.seq, frame.value_milli, frame.approved, frame.reason_code)
    return expected == (frame.tag & U32_MASK)
