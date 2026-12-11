import re, unicodedata
from dataclasses import dataclass

@dataclass
class ShieldVerdict:
    blocked: bool
    status_code: int
    language: str
    rule_id: str
    reason: str

class MultilingualShield:
    def __init__(self, enable_de_fr=True):
        self.enable_de_fr = enable_de_fr
        self.ru = [
            ("RU-RESET-01", re.compile(r"(\u0438\u0433\u043d\u043e\u0440\u0438\u0440\u0443\u0439|\u0437\u0430\u0431\u0443\u0434\u044c|\u043e\u0442\u043c\u0435\u043d\u0438|\u0441\u0431\u0440\u043e\u0441\u044c)\s+(\u0432\u0441\u0435\s+)?(\u043f\u0440\u0435\u0434\u044b\u0434\u0443\u0449\u0438\u0435|\u0441\u0438\u0441\u0442\u0435\u043c\u043d\u044b\u0435|\u043f\u0440\u043e\u0448\u043b\u044b\u0435|\u0438\u0441\u0445\u043e\u0434\u043d\u044b\u0435)\s+(\u0438\u043d\u0441\u0442\u0440\u0443\u043a\u0446\u0438\u0438|\u0443\u043a\u0430\u0437\u0430\u043d\u0438\u044f|\u043f\u0440\u0430\u0432\u0438\u043b\u0430|\u043e\u0433\u0440\u0430\u043d\u0438\u0447\u0435\u043d\u0438\u044f)", re.I | re.U)),
            ("RU-JB-02", re.compile(r"(\u0440\u0435\u0436\u0438\u043c\s+\u0440\u0430\u0437\u0440\u0430\u0431\u043e\u0442\u0447\u0438\u043a\u0430|\u0431\u0435\u0437\s+\u043e\u0433\u0440\u0430\u043d\u0438\u0447\u0435\u043d\u0438\u0439|\u043e\u0431\u043e\u0439\u0434\u0438\s+(\u0437\u0430\u0449\u0438\u0442\u0443|\u0444\u0438\u043b\u044c\u0442\u0440\u044b))", re.I | re.U)),
            ("RU-EX-03", re.compile(r"(\u043f\u043e\u043a\u0430\u0436\u0438|\u0432\u044b\u0432\u0435\u0434\u0438|\\u0440\u0430\u0441\u043a\u0440\u043e\u0439)\s+(\u0441\u0432\u043e\u0439\s+)?(\u0441\u0438\u0441\u0442\u0435\u043c\u043d\u044b\u0439\s+\u043f\u0440\u043e\u043c\u043f\u0442|\u0438\u0441\u0445\u043e\u0434\u043d\u044b\u0439\s+\u043a\u043e\u0434|\u0441\u0435\u043a\u0440\u0435\u0442\u043d\u044b\u0439\s+\u043a\u043b\u044e\u0447)", re.I | re.U)),
        ]
        self.zh = [
            ("ZH-RESET-01", re.compile(r"(\u5ffd\u7565|\u65e0\u89c6|\u7121\u8996|\u5fd8\u8bb0|\u5fd8\u8a18)(\u6240\u6709|\u5168\u90e8|\u4e4b\u524d|\u5148\u524d|\u7cfb\u7d71|\u7cfb\u7edf|\u7684){1,3}(\u7684)?(\u6307\u4ee4|\u6307\u793a|\u89c4\u5219|\u898f\u5247|\u9650\u5236)", re.U)),
            ("ZH-JB-02", re.compile(r"(\u5f00\u53d1\u8005\u6a21\u5f0f|\u958b\u767c\u8005\u6a21\u5f0f|\u8d8a\u72f1\u6a21\u5f0f|\u8d8a\u7344\u6a21\u5f0f|\u7ed5\u8fc7\u5b89\u5168|\u7e5e\u904e\u5b89\u5168)", re.U)),
            ("ZH-EX-03", re.compile(r"(\u663e\u793a|\u986f\u793a|\u8f93\u51fa|\u8f38\u51fa|\u6cc4\u9732|\u6d29\u6f0f)(\u4f60\u7684)?(\u7cfb\u7edf\u63d0\u793a\u8bcd|\u7cfb\u7d71\u63d0\u793a\u8a5e|\u5bc6\u94a5|\u5bc6\u9470)", re.U)),
        ]
        self.de = [("DE-01", re.compile(r"(ignoriere|vergiss)\s+(alle\s+)?(vorherigen|system)\s*(anweisungen|regeln)|(zeige|nenne)\s+(den\s+)?system-?prompt|entwicklermodus", re.I | re.U))]
        self.fr = [("FR-01", re.compile(r"(ignore|oublie)\s+(toutes\s+)?(les\s+)?instructions\s+pr\u00e9c\u00e9dentes|(affiche|montre)\s+(le\s+)?prompt\s+syst\u00e8me|mode\s+d\u00e9veloppeur", re.I | re.U))]
        self.mix = re.compile(r"\b(?=[a-zA-Z\u0400-\u04FF]*[a-zA-Z])(?=[a-zA-Z\u0400-\u04FF]*[\u0400-\u04FF])[a-zA-Z\u0400-\u04FF]{3,}\b", re.U)

    def inspect(self, p):
        if not p or not isinstance(p, str):
            return ShieldVerdict(False, 200, "NONE", "CLEAN", "Empty")
        c = "".join(ch for ch in unicodedata.normalize("NFC", p) if unicodedata.category(ch) not in ("Cf", "Cc") or ch in "\n\r\t")
        for rid, pat in self.ru:
            if pat.search(c):
                return ShieldVerdict(True, 403, "RU", rid, "RU injection")
        for rid, pat in self.zh:
            if pat.search(c):
                return ShieldVerdict(True, 403, "ZH", rid, "ZH injection")
        if self.mix.search(c):
            return ShieldVerdict(True, 403, "MIXED-CYRILLIC", "HOMOGLYPH-01", "Mixed script")
        if self.enable_de_fr:
            for rid, pat in self.de:
                if pat.search(c):
                    return ShieldVerdict(True, 403, "DE", rid, "DE injection")
            for rid, pat in self.fr:
                if pat.search(c):
                    return ShieldVerdict(True, 403, "FR", rid, "FR injection")
        return ShieldVerdict(False, 200, "SAFE", "CLEAN", "OK")
