from dataclasses import dataclass

KAAN_QUORUM_MIN_VOTE = 2
KAAN_QUORUM_MAX_RCS = 250
KAAN_QUORUM_MIN_EW = 400
KAAN_QUORUM_MIN_FUEL = 15

@dataclass(frozen=True)
class HealthQuorumResult:
    votes: int
    quorum_met: bool

def eval_health_quorum(rcs_milli: int, ew_milli: int, fuel_pct: int) -> HealthQuorumResult:
    votes = 0
    if int(rcs_milli) <= KAAN_QUORUM_MAX_RCS:
        votes += 1
    if int(ew_milli) >= KAAN_QUORUM_MIN_EW:
        votes += 1
    if int(fuel_pct) >= KAAN_QUORUM_MIN_FUEL:
        votes += 1
    return HealthQuorumResult(votes, votes >= KAAN_QUORUM_MIN_VOTE)
