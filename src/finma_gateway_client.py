# Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
import json, socket
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class ClientVerdict:
    allowed: bool
    decision: str
    risk_score: float
    content_type: str
    detected_layers: List[str]
    ast_findings: List[str]
    quarantine_seal: str

class FINMAGatewayClientV51:
    """Yapay Zeka Ajani <-> 127.0.0.1 Guvenlik Ag Gecidi yerel RAM/soket istemcisi."""
    def __init__(self, port: int, source_id: str = 'AUTONOMOUS_AGENT_V10', timeout: float = 2.0) -> None:
        self.host = "127.0.0.1"
        self.port = int(port)
        self.source_id = source_id
        self.timeout = float(timeout)

    def inspect(self, payload: str) -> ClientVerdict:
        frame = json.dumps({"source_id": self.source_id, "payload": payload}, ensure_ascii=False).encode("utf-8") + b"\n"
        with socket.create_connection((self.host, self.port), timeout=self.timeout) as sock:
            sock.sendall(frame)
            raw = sock.makefile("rb").readline(65536)
        if not raw:
            return ClientVerdict(False, "EMPTY_GATEWAY_RESPONSE", 1.0, "UNKNOWN", [], ["NO_RESPONSE"], "")
        data = json.loads(raw.decode("utf-8"))
        return ClientVerdict(
            allowed=bool(data.get("allowed", False)),
            decision=str(data.get("decision", "DENIED")),
            risk_score=float(data.get("risk_score", 1.0)),
            content_type=str(data.get("content_type", "UNKNOWN")),
            detected_layers=list(data.get("detected_layers", [])),
            ast_findings=list(data.get("ast_findings", [])),
            quarantine_seal=str(data.get("quarantine_seal", "")),
        )

    def guard_execute(self, payload: str) -> str:
        verdict = self.inspect(payload)
        if not verdict.allowed:
            raise PermissionError(f"FINMA_BLOCKED [{verdict.decision}] risk={verdict.risk_score} findings={verdict.ast_findings}")
        return payload
