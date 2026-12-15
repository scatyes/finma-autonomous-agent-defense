from dataclasses import dataclass

KAAN_MATRIX_MAX_ITEMS = 64
KAAN_MATRIX_MAX_RCS = 250
KAAN_MATRIX_MIN_EW = 400
KAAN_MATRIX_MAX_RISK = 19
KAAN_MATRIX_MIN_CONF = 985

@dataclass(frozen=True)
class GateMatrixSummary:
    total: int
    rcs_ok: int
    ew_ok: int
    risk_ok: int
    conf_ok: int
    all_ok: int

def eval_gate_matrix(values_milli: list[int]) -> GateMatrixSummary:
    if len(values_milli) > KAAN_MATRIX_MAX_ITEMS:
        raise ValueError("matrix item limit exceeded")
    rcs_ok = 0
    ew_ok = 0
    risk_ok = 0
    conf_ok = 0
    all_ok = 0
    for raw in values_milli:
        v = int(raw)
        r_ok = v <= KAAN_MATRIX_MAX_RCS
        e_ok = v >= KAAN_MATRIX_MIN_EW
        k_ok = v <= KAAN_MATRIX_MAX_RISK
        c_ok = v >= KAAN_MATRIX_MIN_CONF
        rcs_ok += int(r_ok)
        ew_ok += int(e_ok)
        risk_ok += int(k_ok)
        conf_ok += int(c_ok)
        if r_ok and e_ok and k_ok and c_ok:
            all_ok += 1
    return GateMatrixSummary(len(values_milli), rcs_ok, ew_ok, risk_ok, conf_ok, all_ok)
