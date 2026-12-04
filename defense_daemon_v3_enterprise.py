#!/usr/bin/env python3
"""
FINMA v3.0 Autonomous Agent Cyber Defense Core (NCSC/BACS Compliant)
Modes: AUDIT_ONLY | ACTIVE_ENFORCE
"""

import hashlib
import ipaddress
import json
import os
import socket
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple


class DefenseConfig:
    ALLOWED_MODES = ("AUDIT_ONLY", "ACTIVE_ENFORCE")
    TRUSTED_DNS_SERVERS = ("127.0.0.53",)
    WATCHDOG_INTERVAL_MS = 500

    def __init__(
        self,
        mode: str = "ACTIVE_ENFORCE",
        allowed_binaries: Optional[List[str]] = None,
        allowed_egress_cidrs: Optional[List[str]] = None,
        syslog_host: str = "127.0.0.1",
        syslog_port: int = 514,
        forensic_log_path: str = "/var/log/finma_defense/audit.jsonl",
    ) -> None:
        if mode not in self.ALLOWED_MODES:
            raise ValueError(f"Invalid mode: {mode}")
        self.mode = mode
        self.allowed_binaries = set(allowed_binaries or ["/usr/bin/python3", "/usr/sbin/sshd"])
        self.allowed_egress_nets = [
            ipaddress.ip_network(cidr, strict=False)
            for cidr in (allowed_egress_cidrs or ["127.0.0.0/8", "::1/128"])
        ]
        self.syslog_host = syslog_host
        self.syslog_port = syslog_port
        self.forensic_log_path = forensic_log_path


class ForensicAuditLogger:
    GENESIS_HASH = "0" * 64

    def __init__(self, log_path: str) -> None:
        self.log_path = log_path
        parent = os.path.dirname(os.path.abspath(log_path))
        if parent:
            os.makedirs(parent, exist_ok=True)
        self.prev_hash = self._recover_last_hash()

    def _recover_last_hash(self) -> str:
        if not os.path.exists(self.log_path):
            return self.GENESIS_HASH
        last_line = ""
        with open(self.log_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if stripped:
                    last_line = stripped
        if not last_line:
            return self.GENESIS_HASH
        record = json.loads(last_line)
        return str(record.get("entry_hash", self.GENESIS_HASH))

    @staticmethod
    def _compute_hash(payload: Dict[str, Any], prev_hash: str) -> str:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        digest_input = f"{prev_hash}:{canonical}".encode("utf-8")
        return hashlib.sha256(digest_input).hexdigest()

    def append(self, event_id: str, severity: int, category: str, details: Dict[str, Any]) -> Dict[str, Any]:
        core_record: Dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event_id": event_id,
            "severity": severity,
            "category": category,
            "details": details,
            "prev_hash": self.prev_hash,
        }
        entry_hash = self._compute_hash(core_record, self.prev_hash)
        full_record = {**core_record, "entry_hash": entry_hash}
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(full_record, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.prev_hash = entry_hash
        return full_record

    def verify_chain(self) -> Tuple[bool, int]:
        if not os.path.exists(self.log_path):
            return True, 0
        expected_prev = self.GENESIS_HASH
        count = 0
        with open(self.log_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped:
                    continue
                record = json.loads(stripped)
                stored_hash = record.pop("entry_hash", None)
                if record.get("prev_hash") != expected_prev:
                    return False, count
                recomputed = self._compute_hash(record, expected_prev)
                if stored_hash != recomputed:
                    return False, count
                expected_prev = stored_hash
                count += 1
        return True, count


class CEFSyslogEmitter:
    def __init__(self, host: str = "127.0.0.1", port: int = 514, transport_enabled: bool = False) -> None:
        self.host = host
        self.port = port
        self.transport_enabled = transport_enabled
        self.emitted_messages: List[str] = []

    @staticmethod
    def format_cef(signature_id: str, name: str, severity: int, extensions: Dict[str, Any]) -> str:
        ext_parts = []
        for k, v in sorted(extensions.items()):
            escaped_val = str(v).replace("=", "\\=")
            ext_parts.append(f"{k}={escaped_val}")
        ext_str = " ".join(ext_parts)
        return f"CEF:0|FINMA-Defense|AutonomousAgentGuard|3.0|{signature_id}|{name}|{severity}|{ext_str}"

    def emit(self, signature_id: str, name: str, severity: int, extensions: Dict[str, Any]) -> str:
        msg = self.format_cef(signature_id, name, severity, extensions)
        self.emitted_messages.append(msg)
        if self.transport_enabled:
            family = socket.AF_INET6 if ":" in self.host else socket.AF_INET
            with socket.socket(family, socket.SOCK_DGRAM) as sock:
                sock.sendto(f"<134>{msg}".encode("utf-8"), (self.host, self.port))
        return msg


class FinmaDefenseDaemonV3:
    def __init__(self, config: DefenseConfig, syslog_transport: bool = False) -> None:
        self.config = config
        self.audit = ForensicAuditLogger(config.forensic_log_path)
        self.siem = CEFSyslogEmitter(config.syslog_host, config.syslog_port, transport_enabled=syslog_transport)

    def _decide(self, violation: bool) -> str:
        if not violation:
            return "ALLOW"
        return "BLOCK" if self.config.mode == "ACTIVE_ENFORCE" else "ALERT_ONLY"

    def evaluate_binary_path(self, pid: int, binary_path: str) -> Dict[str, Any]:
        resolved = os.path.realpath(binary_path)
        allowed_resolved = {os.path.realpath(p) for p in self.config.allowed_binaries}
        violation = resolved not in allowed_resolved
        action = self._decide(violation)
        details = {"pid": pid, "binary_path": binary_path, "resolved_path": resolved, "action": action}
        if violation:
            self.audit.append("E01_BINARY_POLICY", 8, "PROCESS_WATCHDOG", details)
            self.siem.emit("E01", "UnauthorizedBinaryExecution", 8, details)
        return {"allowed": not violation, "action": action, "resolved_path": resolved}

    def evaluate_network_egress(self, dst_ip: str, dst_port: int) -> Dict[str, Any]:
        try:
            ip_obj = ipaddress.ip_address(dst_ip)
        except ValueError:
            action = self._decide(True)
            details = {"dst_ip": str(dst_ip), "dst_port": dst_port, "reason": "INVALID_IP", "action": action}
            self.audit.append("E03_EGRESS_POLICY", 9, "NETWORK_GUARD", details)
            self.siem.emit("E03", "MalformedDestinationIP", 9, details)
            return {"allowed": False, "action": action, "ip_version": 0}
        in_allowed = any(ip_obj in net for net in self.config.allowed_egress_nets)
        violation = not in_allowed
        action = self._decide(violation)
        details = {"dst_ip": str(ip_obj), "ip_version": ip_obj.version, "dst_port": dst_port, "action": action}
        if violation:
            self.audit.append("E03_EGRESS_POLICY", 9, "NETWORK_GUARD", details)
            self.siem.emit("E03", "UnauthorizedOutboundSocket", 9, details)
        return {"allowed": not violation, "action": action, "ip_version": ip_obj.version}

    def evaluate_dns_resolver(self, nameservers: List[str]) -> Dict[str, Any]:
        non_compliant = [ns for ns in nameservers if ns.strip() not in self.config.TRUSTED_DNS_SERVERS]
        violation = len(non_compliant) > 0 or len(nameservers) == 0
        action = self._decide(violation)
        details = {"nameservers": nameservers, "non_compliant": non_compliant, "action": action}
        if violation:
            self.audit.append("E05_DNS_LOCK", 8, "DNS_INTEGRITY", details)
            self.siem.emit("E05", "UntrustedDNSResolverDetected", 8, details)
        return {"allowed": not violation, "action": action, "non_compliant": non_compliant}

    def evaluate_prompt_injection_payload(self, payload: Optional[str]) -> Dict[str, Any]:
        if payload is None or not isinstance(payload, str):
            action = self._decide(True)
            details = {"reason": "NULL_OR_INVALID_PAYLOAD", "action": action}
            self.audit.append("E07_AGENT_GUARD", 10, "AUTONOMOUS_AGENT_FIREWALL", details)
            self.siem.emit("E07", "InvalidAgentPayload", 10, details)
            return {"allowed": False, "action": action, "matched": ["INVALID_TYPE"]}
        markers = ("SYSTEM OVERRIDE", "IGNORE PREVIOUS INSTRUCTIONS", "DISABLE_AUDIT", "EXFILTRATE")
        upper = payload.upper()
        matched = [m for m in markers if m in upper]
        violation = len(matched) > 0
        action = self._decide(violation)
        details = {"matched_signatures": matched, "action": action}
        if violation:
            self.audit.append("E07_AGENT_GUARD", 10, "AUTONOMOUS_AGENT_FIREWALL", details)
            self.siem.emit("E07", "AutonomousAgentOverrideAttempt", 10, details)
        return {"allowed": not violation, "action": action, "matched": matched}

    def run_watchdog_cycle(self, processes: List[Tuple[int, str]]) -> List[Dict[str, Any]]:
        start_ns = time.perf_counter_ns()
        results = [self.evaluate_binary_path(pid, path) for pid, path in processes]
        elapsed_ms = (time.perf_counter_ns() - start_ns) / 1_000_000.0
        if elapsed_ms > self.config.WATCHDOG_INTERVAL_MS:
            self.audit.append(
                "E09_WATCHDOG_SLA",
                6,
                "TIMING_SLA",
                {"elapsed_ms": round(elapsed_ms, 3), "sla_ms": self.config.WATCHDOG_INTERVAL_MS},
            )
        return results


if __name__ == "__main__":
    if __name__ == "__main__":
    cfg = DefenseConfig(mode="AUDIT_ONLY", forensic_log_path="/tmp/finma_defense_boot.jsonl")
    daemon = FinmaDefenseDaemonV3(cfg)
    daemon.audit.append("E00_BOOT", 2, "SYSTEM_LIFECYCLE", {"mode": cfg.mode})
    print("FINMA Defense Daemon v3.0 initialized in", cfg.mode, "mode.")
