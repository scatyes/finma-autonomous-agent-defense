# Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
import hashlib, hmac, json, time
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

@dataclass
class QuarantineRecord:
    vector_hash: str
    source_id: str
    category: str
    strike_count: int
    quarantined_at: float
    release_at: float
    seal_hmac: str

class QuarantineEngineV51:
    def __init__(self, secret_key: bytes, strike_threshold: int = 3, quarantine_ttl_sec: float = 3600.0, critical_severity: float = 0.85) -> None:
        if not secret_key or len(secret_key) < 16:
            raise ValueError("Kriptografik muhur anahtari en az 16 bayt olmalidir.")
        self._secret_key = secret_key
        self.strike_threshold = strike_threshold
        self.quarantine_ttl_sec = quarantine_ttl_sec
        self.critical_severity = critical_severity
        self._strikes: Dict[str, int] = {}
        self._blacklist: Dict[str, QuarantineRecord] = {}
        self._audit_chain: List[str] = ["0" * 64]

    @staticmethod
    def compute_vector_hash(payload: str, category: str) -> str:
        normalized = f"{category.strip().upper()}::{payload.strip()}".encode("utf-8")
        return hashlib.sha256(normalized).hexdigest()

    def _sign_record(self, vector_hash: str, source_id: str, strikes: int, ts: float) -> str:
        prev_hash = self._audit_chain[-1]
        msg = f"{prev_hash}|{vector_hash}|{source_id}|{strikes}|{ts:.6f}".encode("utf-8")
        sig = hmac.new(self._secret_key, msg, hashlib.sha256).hexdigest()
        self._audit_chain.append(sig)
        return sig

    def inspect_and_enforce(self, source_id: str, payload: str, category: str, severity: float, now: Optional[float] = None) -> Tuple[bool, str, Optional[QuarantineRecord]]:
        ts = time.time() if now is None else now
        v_hash = self.compute_vector_hash(payload, category)
        if v_hash in self._blacklist:
            rec = self._blacklist[v_hash]
            if ts < rec.release_at:
                return False, "BLOCKED_ACTIVE_QUARANTINE", rec
            del self._blacklist[v_hash]
            self._strikes[v_hash] = 0
        if severity < 0.35:
            return True, "ALLOWED_CLEAN", None
        current_strikes = self._strikes.get(v_hash, 0) + 1
        self._strikes[v_hash] = current_strikes
        if severity >= self.critical_severity or current_strikes >= self.strike_threshold:
            seal = self._sign_record(v_hash, source_id, current_strikes, ts)
            rec = QuarantineRecord(v_hash, source_id, category.upper(), current_strikes, ts, ts + self.quarantine_ttl_sec, seal)
            self._blacklist[v_hash] = rec
            return False, "QUARANTINED_NOW", rec
        return False, f"REJECTED_STRIKE_{current_strikes}_OF_{self.strike_threshold}", None

    def export_telemetry(self) -> str:
        return json.dumps({"engine": "FINMA_CORE_V5.1", "stdlib_compliant": True, "active_quarantines": len(self._blacklist), "tracked_vectors": len(self._strikes), "chain_head": self._audit_chain[-1]}, ensure_ascii=False, indent=2)
