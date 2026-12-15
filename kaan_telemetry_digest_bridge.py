from dataclasses import dataclass

FNV_OFFSET_BASIS = 2166136261
FNV_PRIME = 16777619
U32_MASK = 0xFFFFFFFF

MIN_CONF_MILLI = 985
MAX_RISK_MILLI = 19
MAX_RCS_MILLI = 250
MIN_LINK_MILLI = 400

@dataclass(frozen=True)
class DigestSnapshot:
    sample_count: int
    min_milli: int
    max_milli: int
    sum_milli: int
    mean_milli: int
    rcs_pass_count: int
    ew_pass_count: int
    risk_pass_count: int
    conf_pass_count: int
    fnv1a_hash: int

class TelemetryDigest:
    def __init__(self) -> None:
        self.sample_count = 0
        self.min_milli = U32_MASK
        self.max_milli = 0
        self.sum_milli = 0
        self.rcs_pass_count = 0
        self.ew_pass_count = 0
        self.risk_pass_count = 0
        self.conf_pass_count = 0
        self.fnv1a_hash = FNV_OFFSET_BASIS

    def push(self, value_milli: int) -> None:
        v = int(value_milli) & U32_MASK
        if v < self.min_milli:
            self.min_milli = v
        if v > self.max_milli:
            self.max_milli = v
        self.sample_count += 1
        self.sum_milli = (self.sum_milli + v) & U32_MASK
        if v <= MAX_RCS_MILLI:
            self.rcs_pass_count += 1
        if v >= MIN_LINK_MILLI:
            self.ew_pass_count += 1
        if v <= MAX_RISK_MILLI:
            self.risk_pass_count += 1
        if v >= MIN_CONF_MILLI:
            self.conf_pass_count += 1
        for shift in (0, 8, 16, 24):
            octet = (v >> shift) & 0xFF
            self.fnv1a_hash = ((self.fnv1a_hash ^ octet) * FNV_PRIME) & U32_MASK

    def snapshot(self) -> DigestSnapshot:
        mean_val = 0 if self.sample_count == 0 else self.sum_milli // self.sample_count
        min_val = 0 if self.sample_count == 0 else self.min_milli
        return DigestSnapshot(
            self.sample_count,
            min_val,
            self.max_milli,
            self.sum_milli,
            mean_val,
            self.rcs_pass_count,
            self.ew_pass_count,
            self.risk_pass_count,
            self.conf_pass_count,
            self.fnv1a_hash,
        )
