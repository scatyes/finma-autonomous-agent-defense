import hashlib
import hmac
import time
from typing import Dict, Any

VERSION = "5.0.0"
MAX_DRIFT_SECONDS = 30
MIN_ENTROPY_LEN = 16


class BiometricReserveVaultV50:
    def __init__(self, master_seed: str):
        if not master_seed or len(master_seed) < MIN_ENTROPY_LEN:
            raise ValueError("VERI EKSIK: Yetersiz master_seed entropisi")
        self._seed = master_seed.encode("utf-8")
        self._revoked_nonces = set()

    def issue_reserve_token(self, operator_id: str, bio_hash: str, timestamp: int | None = None) -> Dict[str, Any]:
        if not operator_id or not bio_hash or len(bio_hash) < 32:
            return {"status": "DENIED", "reason": "VERI EKSIK", "version": VERSION}
        ts = int(timestamp if timestamp is not None else time.time())
        nonce = hashlib.sha256(f"{operator_id}:{bio_hash}:{ts}".encode("utf-8")).hexdigest()[:24]
        sig = hmac.new(self._seed, f"{operator_id}|{bio_hash}|{ts}|{nonce}".encode("utf-8"), hashlib.sha256).hexdigest()
        return {
            "status": "ISSUED",
            "version": VERSION,
            "operator_id": operator_id,
            "timestamp": ts,
            "nonce": nonce,
            "signature": sig,
        }

    def verify_reserve_token(self, token: Dict[str, Any], bio_hash: str, now_ts: int | None = None) -> Dict[str, Any]:
        if not isinstance(token, dict) or not bio_hash:
            return {"valid": False, "reason": "VERI EKSIK", "version": VERSION}
        nonce = token.get("nonce", "")
        if nonce in self._revoked_nonces:
            return {"valid": False, "reason": "REPLAY_DETECTED", "version": VERSION}
        ts = int(token.get("timestamp", 0))
        now = int(now_ts if now_ts is not None else time.time())
        if abs(now - ts) > MAX_DRIFT_SECONDS:
            return {"valid": False, "reason": "TEMPORAL_DRIFT_EXCEEDED", "version": VERSION}
        operator_id = token.get("operator_id", "")
        expected = hmac.new(self._seed, f"{operator_id}|{bio_hash}|{ts}|{nonce}".encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, str(token.get("signature", ""))):
            return {"valid": False, "reason": "SIGNATURE_MISMATCH", "version": VERSION}
        self._revoked_nonces.add(nonce)
        return {"valid": True, "operator_id": operator_id, "version": VERSION}