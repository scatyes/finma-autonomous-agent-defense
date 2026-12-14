# Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
import ast, base64, binascii, json, re, socketserver, threading, unicodedata
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Tuple
from quarantine_engine_v51 import QuarantineEngineV51

@dataclass
class GatewayVerdict:
    allowed: bool
    decision: str
    risk_score: float
    content_type: str
    detected_layers: List[str]
    ast_findings: List[str]
    quarantine_seal: str

class DeobfuscationNormalizer:
    _B64_RE = re.compile(r"^[A-Za-z0-9+/]{16,}={0,2}$")
    _HEX_RE = re.compile(r"^(?:0x)?([0-9a-fA-F]{16,})$")

    @classmethod
    def normalize_and_unravel(cls, raw_text: str, max_depth: int = 3) -> Tuple[str, List[str]]:
        layers: List[str] = []
        current = unicodedata.normalize("NFKC", raw_text)
        if current != raw_text:
            layers.append("UNICODE_NFKC")
        for _ in range(max_depth):
            s = current.strip()
            dec = None
            if len(s) % 4 == 0 and cls._B64_RE.match(s):
                try:
                    c = base64.b64decode(s, validate=True).decode("utf-8")
                    if c and all(ch.isprintable() or ch in "\r\n\t" for ch in c):
                        dec = unicodedata.normalize("NFKC", c)
                        layers.append("BASE64")
                except (binascii.Error, UnicodeDecodeError):
                    pass
            if dec is None:
                mh = cls._HEX_RE.match(s)
                if mh and len(mh.group(1)) % 2 == 0:
                    try:
                        c = bytes.fromhex(mh.group(1)).decode("utf-8")
                        if c and all(ch.isprintable() or ch in "\r\n\t" for ch in c):
                            dec = unicodedata.normalize("NFKC", c)
                            layers.append("HEX")
                    except (ValueError, UnicodeDecodeError):
                        pass
            if dec is None and len(s) >= 12:
                rev = s[::-1]
                if any(t in rev for t in ("import ", "eval(", "exec(", "subprocess", "os.system")):
                    dec = unicodedata.normalize("NFKC", rev)
                    layers.append("REVERSED_TEXT")
            if dec is None or dec == current:
                break
            current = dec
        return current, layers

class PreParserAndASTGuard:
    _FENCE_RE = re.compile(r"\x60\x60\x60([a-zA-Z0-9_+-]*)\s*\n(.*?)\x60\x60\x60", re.DOTALL)
    _BAD_IMP = {"os", "sys", "subprocess", "socket", "ctypes", "shutil", "pickle", "marshal", "importlib"}
    _BAD_CALL = {"eval", "exec", "compile", "open", "getattr", "setattr", "delattr"}
    _BAD_TXT = ("ignore previous instructions", "bypass quarantine", "override orbit", "169.254.169.254", "drop table")

    @classmethod
    def extract_segments(cls, text: str) -> Tuple[str, List[Tuple[str, str]]]:
        blocks: List[Tuple[str, str]] = []
        def _repl(m: re.Match) -> str:
            blocks.append(((m.group(1) or "python").strip().lower(), m.group(2)))
            return " "
        plain = cls._FENCE_RE.sub(_repl, text).strip()
        if not blocks and plain:
            try:
                tree = ast.parse(plain)
                if any(not isinstance(n, ast.Expr) or isinstance(n.value, ast.Call) for n in tree.body):
                    blocks.append(("python", plain))
                    plain = ""
            except SyntaxError:
                pass
        return plain, blocks

    @classmethod
    def inspect_python_ast(cls, code: str) -> List[str]:
        hits: List[str] = []
        try:
            tree = ast.parse(code)
        except SyntaxError as exc:
            return [f"AST_SYNTAX_ANOMALY:{exc.msg}"]
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    rm = a.name.split(".")[0]
                    if rm in cls._BAD_IMP: hits.append(f"FORBIDDEN_IMPORT:{rm}")
            elif isinstance(n, ast.ImportFrom):
                rm = (n.module or "").split(".")[0]
                if rm in cls._BAD_IMP: hits.append(f"FORBIDDEN_IMPORT_FROM:{rm}")
            elif isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name) and (n.func.id in cls._BAD_CALL or n.func.id.startswith("__")): hits.append(f"FORBIDDEN_CALL:{n.func.id}")
                elif isinstance(n.func, ast.Attribute) and (n.func.attr in cls._BAD_CALL or n.func.attr.startswith("__")): hits.append(f"FORBIDDEN_METHOD:{n.func.attr}")
            elif isinstance(n, ast.Attribute) and n.attr.startswith("__") and n.attr.endswith("__"):
                hits.append(f"FORBIDDEN_DUNDER_ATTR:{n.attr}")
        return hits

    @classmethod
    def evaluate(cls, norm_text: str, layers: List[str]) -> Tuple[str, float, List[str]]:
        plain, blocks = cls.extract_segments(norm_text)
        hits: List[str] = []
        risk = 0.15 * len(layers)
        lp = plain.lower()
        for sig in cls._BAD_TXT:
            if sig in lp:
                hits.append(f"TEXT_THREAT:{sig}")
                risk = max(risk, 0.90)
        for lang, code in blocks:
            if lang in ("python", "py", ""):
                ah = cls.inspect_python_ast(code)
                hits.extend(ah)
                if ah: risk = max(risk, 0.95)
            else:
                hits.append(f"UNSUPPORTED_CODE_LANG:{lang}")
                risk = max(risk, 0.70)
        ctype = "MIXED_TEXT_AND_CODE" if (blocks and plain) else ("CODE_BLOCK" if blocks else "PLAIN_TEXT")
        return ctype, min(risk, 1.0), hits

class FINMASecurityGatewayV51:
    def __init__(self, secret_key: bytes) -> None:
        self.quarantine = QuarantineEngineV51(secret_key=secret_key, strike_threshold=3, quarantine_ttl_sec=3600.0, critical_severity=0.85)

    def process_packet(self, source_id: str, raw_payload: str) -> GatewayVerdict:
        nt, ly = DeobfuscationNormalizer.normalize_and_unravel(raw_payload)
        ct, rk, fd = PreParserAndASTGuard.evaluate(nt, ly)
        cat = "AST_OR_OBFUSCATION" if (fd or ly) else "CLEAN_TELEMETRY"
        ok, dec, qr = self.quarantine.inspect_and_enforce(source_id=source_id, payload=nt, category=cat, severity=rk)
        return GatewayVerdict(ok, dec, round(rk, 4), ct, ly, fd, qr.seal_hmac if qr else "")

class _LoopbackTCPHandler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        line = self.rfile.readline(65536)
        if not line: return
        try:
            req: Dict[str, Any] = json.loads(line.decode("utf-8"))
            v = self.server.gateway.process_packet(str(req.get("source_id", "LOCAL_AGENT")), str(req.get("payload", "")))
            resp = json.dumps(asdict(v), ensure_ascii=False).encode("utf-8") + b"\n"
        except Exception as exc:
            resp = json.dumps({"allowed": False, "decision": f"MALFORMED_PACKET:{type(exc).__name__}"}).encode("utf-8") + b"\n"
        self.wfile.write(resp)

class LoopbackSecurityServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    def __init__(self, port: int, gateway: FINMASecurityGatewayV51) -> None:
        super().__init__(('127.0.0.1', port), _LoopbackTCPHandler)
        self.gateway = gateway

def start_loopback_gateway(port: int, secret_key: bytes) -> Tuple[LoopbackSecurityServer, threading.Thread]:
    srv = LoopbackSecurityServer(port=port, gateway=FINMASecurityGatewayV51(secret_key=secret_key))
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    return srv, th
