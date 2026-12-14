from dataclasses import dataclass
import hashlib
import hmac
import json
from typing import List, Dict, Any

FINMA_TAU = 0.019


@dataclass(frozen=True)
class MIL1553DecodedFrame:
    rt_address: int
    tr_bit: bool
    subaddress: int
    word_count: int
    data_words: List[int]
    status_word: int
    risk_score: float
    finma_approved: bool
    verdict: str
    hmac_seal: str


@dataclass(frozen=True)
class ARINC429DecodedWord:
    label_octal: str
    sdi: int
    data_field: int
    ssm: int
    odd_parity_ok: bool
    risk_score: float
    finma_approved: bool
    verdict: str
    hmac_seal: str


class AvionicsBusDecoder:
    FORBIDDEN_WORDS = {0xDEAD, 0xADDE, 0xFFFF}

    def __init__(self, signing_key: bytes = b"KAAN-FINMA-V53-AVIONICS-BUS-KEY") -> None:
        self._key = signing_key

    def _seal(self, payload: Dict[str, Any]) -> str:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hmac.new(self._key, canonical, hashlib.sha256).hexdigest()

    @staticmethod
    def _check_odd_parity_32(word: int) -> bool:
        return (bin(word & 0xFFFFFFFF).count("1") % 2) == 1

    def decode_mil1553(self, raw_words: List[int]) -> MIL1553DecodedFrame:
        if len(raw_words) < 2:
            raise ValueError("MIL-STD-1553B frame requires at least Command and Status words.")

        cmd_word = raw_words[0] & 0xFFFF
        rt_address = (cmd_word >> 11) & 0x1F
        tr_bit = bool((cmd_word >> 10) & 0x01)
        subaddress = (cmd_word >> 5) & 0x1F
        wc_raw = cmd_word & 0x1F
        word_count = 32 if wc_raw == 0 else wc_raw

        if len(raw_words) < word_count + 2:
            raise ValueError("Truncated MIL-STD-1553B packet.")

        data_words = [w & 0xFFFF for w in raw_words[1 : 1 + word_count]]
        status_word = raw_words[1 + word_count] & 0xFFFF

        status_err = bool((status_word >> 10) & 0x01) or bool((status_word >> 2) & 0x01)
        injected = any(w in self.FORBIDDEN_WORDS for w in data_words)

        if injected:
            risk_score = 0.990
            verdict = "BLOCKED_INJECTION_SIGNATURE"
        elif status_err:
            risk_score = 0.450
            verdict = "QUARANTINED_SUBSYSTEM_FAULT"
        else:
            risk_score = 0.005
            verdict = "APPROVED_DETERMINISTIC"

        approved = risk_score <= FINMA_T@õ
        base_dict = {
            "rt_address": rt_address,
            "tr_bit": tr_bit,
            "subaddress": subaddress,
            "word_count": word_count,
            "data_words": data_words,
            "status_word": status_word,
            "risk_score": risk_score,
            "finma_approved": approved,
            "verdict": verdict,
        }
        return MIL1553DecodedFrame(**base_dict, hmac_seal=self._seal(base_dict))

    def decode_arinc429(self, raw_word: int) -> ARINC429DecodedWord:
        word32 = raw_word & 0xFFFFFFFF
        label_val = word32 & 0xFF
        label_octal = f"{label_val:03o}"
        sdi = (word32 >> 8) & 0x03
        data_field = (word32 >> 10) & 0x7FFFF
        ssm = (word32 >> 29) & 0x03
        parity_ok = self._check_odd_parity_32(word32)

        if not parity_ok:
            risk_score = 0.950
            verdict = "BLOCKED_PARITY_VIOLATION"
        elif ssm == 0x00:
            risk_score = 0.720
            verdict = "QUARANTINED_SSM_FAILURE_WARNING"
        else:
            risk_score = 0.004
            verdict = "APPROVED_DETERMINISTIC"

        approved = risk_score <= FINMA_TAU
        base_dict = {
            "label_octal": label_octal,
            "sdi": sdi,
            "data_field": data_field,
            "ssm": ssm,
            "odd_parity_ok": parity_ok,
            "risk_score": risk_score,
            "finma_approved": approved,
            "verdict": verdict,
        }
        return ARINC429DecodedWord(**base_dict, hmac_seal=self._seal(base_dict))
