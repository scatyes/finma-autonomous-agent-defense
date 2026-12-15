from dataclasses import dataclass

KAAN_AUDIT_MAX_RCS_MILLI = 250
KAAN_AUDIT_MIN_LINK_MILLI = 400
KAAN_AUDIT_MAX_RISK_MILLI = 19
KAAN_AUDIT_MIN_CONF_MILLI = 985

@dataclass(frozen=True)
class AuditFlags:
    rcs_ok: bool
    ew_ok: bool
    risk_ok: bool
    conf_ok: bool
    rcs_headroom_milli: int
    ew_gap_milli: int

def eval_audit_flags(value_milli: int) -> AuditFlags:
    v = int(value_milli)
    rcs_ok = v <= KAAN_AUDIT_MAX_RCS_MILLI
    ew_ok = v >= KAAN_AUDIT_MIN_LINK_MILLI
    risk_ok = v <= KAAN_AUDIT_MAX_RISK_MILLI
    conf_ok = v >= KAAN_AUDIT_MIN_CONF_MILLI
    headroom = (KAAN_AUDIT_MAX_RCS_MILLI - v) if rcs_ok else 0
    ew_gap = (KAAN_AUDIT_MIN_LINK_MILLI - v) if not ew_ok else 0
    return AuditFlags(rcs_ok, ew_ok, risk_ok, conf_ok, headroom, ew_gap)
