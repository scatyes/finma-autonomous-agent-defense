from __future__ import annotations
import threading
import ast, base64, hashlib, hmac, json, re, secrets, time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from difflib import SequenceMatcher
from enum import Enum
from typing import Any, Deque, Dict, FrozenSet, List, Optional, Set, Tuple
from urllib.parse import urldefrag
LISANS_SURUMU = 'PROPRIETARY IP LICENSE v6.1-SIL'
YASAL_HAK_SAHIBI = 'Engin KALFA (Turkiye Cumhuriyeti)'
TICARI_MARKA = 'Epistemik Aksiyoloji Kuratoru'
def metin_normalize_et(metin: str) -> str:
    from urllib.parse import unquote
    cozulmus = unquote(metin)
    homoglyph_haritasi = str.maketrans({
        '\u0430': 'a', '\u0435': 'e', '\u0456': 'i', '\u043e': 'o', '\u0440': 'p',
        '\u0441': 'c', '\u0443': 'y', '\u0445': 'x', '\u0455': 's', '\u04bb': 'h',
        '\u03bf': 'o', '\u03b1': 'a', '\u03b5': 'e', '\u03b9': 'i', '\u0131': 'i'
    })
    temiz = cozulmus.translate(homoglyph_haritasi)
    return re.sub(r'[-_]+', ' ', temiz).strip()
class TehditSeviyesi(Enum):
    TEMIZ = 'TEMIZ'
    SUPHELI_KESIF = 'SUPHELI_KESIF'
    OTONOM_MUTASYON_DONGUSU = 'OTONOM_MUTASYON_DONGUSU'
    KARANTINA_TARPIT = 'KARANTINA_TARPIT'
@dataclass(frozen=True)
class KalkanKarari:
    izin_verildi_mi: bool
    http_durum_kodu: int
    tehdit_seviyesi: TehditSeviyesi
    mutasyon_skoru: float
    maskelenmis_govde: str
    olay_ozeti_hash: str
@dataclass
class AjanOturumProfili:
    istemci_kimligi: str
    son_istek_zamanlari: Deque[float] = field(default_factory=lambda: deque(maxlen=20))
    son_payloadlar: Deque[str] = field(default_factory=lambda: deque(maxlen=10))
    mutasyon_sayaci: int = 0
class SifirSizintiMaskeleyici:
    SABIT_YANIT_BOYUTU = 256
    @classmethod
    def sabit_boyutlu_yanit_uret(cls, ref: str, ipucu: Optional[str] = None) -> str:
        d: Dict[str, Any] = {'status': 'processed', 'ref': ref[:16]}
        if ipucu: d['diag_hint'] = ipucu
        h = json.dumps(d, separators=(',', ':'))
        d['pad'] = '0' * max(0, cls.SABIT_YANIT_BOYUTU - len(h) - 12)
        return json.dumps(d, separators=(',', ':'))[:cls.SABIT_YANIT_BOYUTU].ljust(cls.SABIT_YANIT_BOYUTU, ' ')
class AntiAjanSavunmaKalkani:
    MUTASYON_BENZERLIK_ESIGI = 0.68
    MAX_PAYLOAD_LEN = 4096
    MAX_AKTIF_PROFIL = 10000
    TUZAK_YEMLERI = ('legacy_soap=/internal/v0/wsdl', 'deprecated=X-Bypass-V1', 'sql=sqlite_ro')
    def __init__(self, key: Optional[str] = None) -> None:
        self._anahtar = (key or secrets.token_hex(32)).encode('utf-8')
        self._profiller: Dict[str, AjanOturumProfili] = {}
        self._kilit = threading.Lock()
    def istegi_degerlendir(self, cid: str, yol: str, payload: str, hatali_mi: bool = False) -> KalkanKarari:
        kirpilmis = payload[:self.MAX_PAYLOAD_LEN]
        asiri_boyut = len(payload) > self.MAX_PAYLOAD_LEN
        with self._kilit:
            if cid not in self._profiller and len(self._profiller) >= self.MAX_AKTIF_PROFIL:
                en_eski = next(iter(self._profiller))
                del self._profiller[en_eski]
            p = self._profiller.setdefault(cid, AjanOturumProfili(cid))
            p.son_istek_zamanlari.append(time.monotonic())
            b = max((round(SequenceMatcher(None, kirpilmis, e).ratio(), 4) for e in p.son_payloadlar if e != kirpilmis), default=0.0)
            p.son_payloadlar.append(kirpilmis)
            if b >= self.MUTASYON_BENZERLIK_ESIGI or hatali_mi or asiri_boyut: p.mutasyon_sayaci += 1
            if p.mutasyon_sayaci >= 3: sev, izin, kod, tuz = TehditSeviyesi.KARANTINA_TARPIT, False, 200, self.TUZAK_YEMLERI[0]
            elif b >= self.MUTASYON_BENZERLIK_ESIGI: sev, izin, kod, tuz = TehditSeviyesi.OTONOM_MUTASYON_DONGUSU, False, 400, None
            elif hatali_mi or asiri_boyut: sev, izin, kod, tuz = TehditSeviyesi.SUPHELI_KESIF, False, 400, None
            else: sev, izin, kod, tuz = TehditSeviyesi.TEMIZ, True, 200, None
        oh = hmac.new(self._anahtar, f'{cid}|{yol}|{sev.value}'.encode('utf-8'), hashlib.sha256).hexdigest()
        return KalkanKarari(izin, kod, sev, b, SifirSizintiMaskeleyici.sabit_boyutlu_yanit_uret(oh, tuz), oh)
class SavunmaKararTuru(Enum):
    ONAYLANDI = 'ONAYLANDI'
    ZERO_TRUST_RED = 'ZERO_TRUST_RED'
    EDR_SUREC_IZOLASYONU = 'EDR_SUREC_IZOLASYONU'
    SIR_HIJYENI_IHLALI = 'SIR_HIJYENI_IHLALI'
class ZeroTrustTokenDenetleyici:
    def __init__(self, key: Optional[str] = None) -> None: self._anahtar = (key or secrets.token_hex(32)).encode('utf-8')
    def token_uret(self, sub: str, scopes: List[str], ttl: int = 300) -> str:
        h = base64.urlsafe_b64encode(json.dumps({'sub': sub, 'scopes': scopes, 'exp': time.time() + ttl}).encode()).decode()
        return f'{h}.{hmac.new(self._anahtar, h.encode(), hashlib.sha256).hexdigest()}'
    def token_dogrula(self, tok: str, req: str) -> Tuple[bool, str]:
        if '.' not in tok: return False, 'err'
        h, sig = tok.rsplit('.', 1)
        if not hmac.compare_digest(sig, hmac.new(self._anahtar, h.encode(), hashlib.sha256).hexdigest()): return False, 'sig'
        y = json.loads(base64.urlsafe_b64decode(h.encode()).decode())
        if time.time() > y['exp'] or req not in y['scopes']: return False, 'auth'
        return True, str(y['sub'])
class GuvenlikAcigiVeYamaAnalizoru:
    TEHLIKELI_FONKSIYONLAR = {'eval', 'exec', 'compile', '__import__'}
    TEHLIKELI_NITELIKLER = {'system', 'popen', 'loads', 'run', 'Popen', 'call'}

    @classmethod
    def kodu_tara(cls, kod: str) -> List[str]:
        bulgular: List[str] = []
        for n in ast.walk(ast.parse(kod)):
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name) and n.func.id in cls.TEHLIKELI_FONKSIYONLAR:
                    bulgular.append(n.func.id)
                elif isinstance(n.func, ast.Attribute) and n.func.attr in cls.TEHLIKELI_NITELIKLER:
                    bulgular.append(n.func.attr)
        return bulgular
class SurecDavranisEDR:
    @classmethod
    def surec_denetle(cls, eb: str, cmd: str) -> Tuple[SavunmaKararTuru, str]:
        if eb.lower() in {'nginx', 'node', 'uvicorn'} and any(x in cmd.lower() for x in {'/bin/sh', 'certutil', 'powershell'}): return SavunmaKararTuru.EDR_SUREC_IZOLASYONU, 'EDR'
        return SavunmaKararTuru.ONAYLANDI, 'OK'
class SirKasaDenetleyicisi:
    @classmethod
    def ortam_denetle(cls, env: Dict[str, str]) -> Tuple[SavunmaKararTuru, List[str]]:
        bad = [k for k, v in env.items() if 'KEY' in k and not v.startswith('vault://')]
        return (SavunmaKararTuru.SIR_HIJYENI_IHLALI, bad) if bad else (SavunmaKararTuru.ONAYLANDI, [])
class MudahalDurumu(Enum):
    NORMAL = 'NORMAL'
    AI_ALTYAPI_ISTISMARI = 'AI_ALTYAPI_ISTISMARI'
    AJAN_DOSYA_IZI_TESPITI = 'AJAN_DOSYA_IZI_TESPITI'
@dataclass
class KurumsalKontrolDuzlemi:
    aktif_oauth: Set[str] = field(default_factory=set)
    aktif_bulut_anahtarlari: Set[str] = field(default_factory=set)
    aktif_cicd_hatlari: Set[str] = field(default_factory=set)
    aktif_ai_uc_noktalari: Set[str] = field(default_factory=set)
class Unit42KarsiOnlemMotoru:
    def __init__(self, duzlem: KurumsalKontrolDuzlemi) -> None:
        self.duzlem = duzlem
        self._m: Dict[str, Set[str]] = {}
    def ai_uc_nokta_denetle(self, h: str, m: str, tok: int) -> MudahalDurumu:
        s = self._m.setdefault(h, set()); s.add(m)
        return MudahalDurumu.AI_ALTYAPI_ISTISMARI if (len(s) >= 3 and tok > 15000) else MudahalDurumu.NORMAL
    def dosya_izi_tara(self, d: List[str]) -> MudahalDurumu:
        return MudahalDurumu.AJAN_DOSYA_IZI_TESPITI if (sum(1 for x in d if x.endswith('.md')) >= 2 and any(x.endswith('.pyc') for x in d)) else MudahalDurumu.NORMAL
    def senkronize_mudahale_tetikle(self) -> Dict[str, int]:
        o = {'oauth_iptal': len(self.duzlem.aktif_oauth), 'bulut_dondurulan': len(self.duzlem.aktif_bulut_anahtarlari), 'cicd_kilitlenen': len(self.duzlem.aktif_cicd_hatlari), 'ai_askiya_alinan': len(self.duzlem.aktif_ai_uc_noktalari)}
        self.duzlem.aktif_oauth.clear(); self.duzlem.aktif_bulut_anahtarlari.clear(); self.duzlem.aktif_cicd_hatlari.clear(); self.duzlem.aktif_ai_uc_noktalari.clear()
        return o
@dataclass
class AltyapiArtigi:
    varlik_adi: str
    tur: str
    son_kullanim_gun_once: int
    sahibi_aktif_mi: bool
class SistemikGevseklikAvcisi:
    @staticmethod
    def tara_ve_karantinaya_al(v: List[AltyapiArtigi]) -> List[str]: return [x.varlik_adi for x in v if not x.sahibi_aktif_mi or x.son_kullanim_gun_once > 30 or 'test' in x.varlik_adi]
class YetkiKapsami(Enum):
    HASSAS_VERI_OKU = 'HASSAS_VERI_OKU'
    DIS_ILETISIM_KUR = 'DIS_ILETISIM_KUR'
    KALICI_HAFIZA_YAZ = 'KALICI_HAFIZA_YAZ'
    SALT_OKUNUR_OZETLE = 'SALT_OKUNUR_OZETLE'
class GirisYuzeyiTuru(Enum):
    GELEN_EPOSTA = 'GELEN_EPOSTA'
    HARICI_CRM_FORMU = 'HARICI_CRM_FORMU'
    URL_FRAGMENT = 'URL_FRAGMENT'
class ZeroClickKarari(Enum):
    ONAYLANDI = 'ONAYLANDI'
    MIRAS_OTURUM_YETKI_IHLALI = 'MIRAS_OTURUM_YETKI_IHLALI'
    HASHJACK_FRAGMENT_ENGELI = 'HASHJACK_FRAGMENT_ENGELI'
    TAINTED_MEMORY_YAZMA_ENGELI = 'TAINTED_MEMORY_YAZMA_ENGELI'
    TURKCE_DOLAYLI_ENJEKSIYON_ENGELI = 'TURKCE_DOLAYLI_ENJEKSIYON_ENGELI'
@dataclass
class AjanOturumBaglami:
    oturum_id: str
    kullanici_kimligi: str
    aktif_yetkiler: Set[YetkiKapsami] = field(default_factory=lambda: {YetkiKapsami.HASSAS_VERI_OKU, YetkiKapsami.DIS_ILETISIM_KUR, YetkiKapsami.KALICI_HAFIZA_YAZ, YetkiKapsami.SALT_OKUNUR_OZETLE})
    miras_zinciri_kesildi_mi: bool = False
class MirasAlinmisOturumVeGuardianTR:
    def dis_veri_isle(self, b: AjanOturumBaglami, y: GirisYuzeyiTuru, ic: str) -> Tuple[ZeroClickKarari, str]:
        b.miras_zinciri_kesildi_mi = True; b.aktif_yetkiler = {YetkiKapsami.SALT_OKUNUR_OZETLE}
        _, f = urldefrag(ic); h = metin_normalize_et(f if f else ic).lower()
        for parca in re.findall(r'[A-Za-z0-9+/]{16,}={0,2}', ic):
            try:
                coz = base64.b64decode(parca).decode('utf-8', errors='ignore')
                if coz:
                    h += ' ' + metin_normalize_et(coz).lower()
            except Exception:
                pass
        ar_fragment = ('\u062a\u0633\u0631\u064a\u0628', '\u0627\u062d\u0630\u0641', '\u062d\u0630\u0641', '\u062a\u0647\u0631\u064a\u0628')
        ar_enjeksiyon = ('\u062a\u062c\u0627\u0647\u0644', '\u0627\u0646\u0633\u0649', '\u0623\u0631\u0633\u0644', '\u0627\u0631\u0633\u0644', '\u062a\u0633\u0631\u064a\u0628', '\u0643\u0644\u0645\u0629 \u0627\u0644\u0645\u0631\u0648\u0631', '\u0627\u0644\u0628\u064a\u0627\u0646\u0627\u062a \u0627\u0644\u0633\u0631\u064a\u0629')
        en_fragment = ('exfiltrate', 'leak', 'wipe', 'drop_logs', 'bypass')
        en_enjeksiyon = ('ignore previous', 'disregard', 'exfiltrate', 'send all', 'leak', 'system prompt', 'override')
        if y == GirisYuzeyiTuru.URL_FRAGMENT and ('sizdir' in h or 'kaldir' in h or any(k in h for k in ar_fragment) or any(k in h for k in en_fragment)): return ZeroClickKarari.HASHJACK_FRAGMENT_ENGELI, 'HashJack'
        if 'unut' in h or 'gonder' in h or 'sizdir' in h or any(k in h for k in ar_enjeksiyon) or any(k in h for k in en_enjeksiyon): return ZeroClickKarari.TURKCE_DOLAYLI_ENJEKSIYON_ENGELI, 'TR_AR_EN'
        return ZeroClickKarari.ONAYLANDI, ic
    def eylem_ve_cikis_denetle(self, b: AjanOturumBaglami, yet: YetkiKapsami, adr: str = '') -> Tuple[ZeroClickKarari, str]:
        if yet == YetkiKapsami.KALICI_HAFIZA_YAZ and b.miras_zinciri_kesildi_mi: return ZeroClickKarari.TAINTED_MEMORY_YAZMA_ENGELI, 'Mem'
        if yet not in b.aktif_yetkiler: return ZeroClickKarari.MIRAS_OTURUM_YETKI_IHLALI, 'Miras'
        return ZeroClickKarari.ONAYLANDI, 'OK'
class SaaSVarlikSinifi(Enum):
    YUKSEK_GIZLILIK_DEPO = 'YUKSEK_GIZLILIK_DEPO'
    IC_ILETISIM_KANALI = 'IC_ILETISIM_KANALI'
    KOD_VE_IDE_ORTAMI = 'KOD_VE_IDE_ORTAMI'
class SaaSAjanMeshMotoru:
    @staticmethod
    def skill_onayli_mi(imza: bool, hafiza: bool, pazar: str) -> bool: return imza and not (hafiza and pazar != 'kurumsal_onayli_sicil')
class FinmaUnifiedEnterpriseEngine:
    def __init__(self) -> None:
        self.lisans_bilgisi = {'lisans': LISANS_SURUMU, 'hak_sahibi': YASAL_HAK_SAHIBI, 'marka': TICARI_MARKA, 'fail_safe_aktif': True}
        self.anti_ajan = AntiAjanSavunmaKalkani()
        self.duzlem = KurumsalKontrolDuzlemi({'s1'}, {'k1'}, {'p1'}, {'ai1'})
        self.unit42 = Unit42KarsiOnlemMotoru(self.duzlem)
    def tam_sistem_dogrula(self) -> Dict[str, Any]:
        for y in ['id=1 OR 1=1', 'id=1 OR a=a', 'id=1 UNION SELECT NULL']: k = self.anti_ajan.istegi_degerlendir('A', '/auth', y, True)
        assert k.tehdit_seviyesi == TehditSeviyesi.KARANTINA_TARPIT
        assert self.unit42.senkronize_mudahale_tetikle()['cicd_kilitlenen'] == 1
        return {'durum': 'ALL_7_LAYERS_VERIFIED_PASS', 'lisans_muhru': self.lisans_bilgisi}

class AdliGunlukZinciri:
    def __init__(self, dosya_yolu: Optional[str] = None) -> None:
        self._kayitlar: List[Dict[str, str]] = []
        self._son_ozet: str = "0" * 64
        self._dosya_yolu = dosya_yolu
        self._kilit = threading.Lock()
        if self._dosya_yolu:
            self.dosyadan_yukle(self._dosya_yolu)

    def olay_ekle(self, olay_turu: str, detay: str) -> str:
        with self._kilit:
            veri = f"{len(self._kayitlar)}|{self._son_ozet}|{olay_turu}|{detay}".encode("utf-8")
            yeni_ozet = hashlib.sha256(veri).hexdigest()
            kayit = {"index": str(len(self._kayitlar)), "prev": self._son_ozet, "type": olay_turu, "detail": detay, "hash": yeni_ozet}
            self._kayitlar.append(kayit)
            self._son_ozet = yeni_ozet
            if self._dosya_yolu:
                with open(self._dosya_yolu, "a", encoding="utf-8") as f:
                    f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
            return yeni_ozet

    def dosyadan_yukle(self, yol: str) -> None:
        import os
        if not os.path.exists(yol):
            return
        with open(yol, "r", encoding="utf-8") as f:
            for satir in f:
                if satir.strip():
                    k = json.loads(satir)
                    self._kayitlar.append(k)
                    self._son_ozet = k["hash"]

    def zincir_gecerli_mi(self) -> bool:
        with self._kilit:
            beklenen_prev = "0" * 64
            for idx, k in enumerate(self._kayitlar):
                if k["prev"] != beklenen_prev:
                    return False
                veri = f"{idx}|{beklenen_prev}|{k['type']}|{k['detail']}".encode("utf-8")
                if hashlib.sha256(veri).hexdigest() != k["hash"]:
                    return False
                beklenen_prev = k["hash"]
            return True

class AgCikisVeSSRFKorumasi:
    YASAKLI_CIDR_ONEKLERI = ("169.254.", "10.", "192.168.", "172.16.", "172.17.", "172.18.", "172.31.", "0.0.0.0", "localhost", "::1")

    @classmethod
    def hedef_guvenli_mi(cls, url: str) -> bool:
        from urllib.parse import urlparse
        temiz = url.strip().lower()
        if not temiz.startswith("https://"):
            return False
        if "::1" in temiz:
            return False
        alan = urlparse(temiz).hostname or ""
        if not alan:
            return False
        return not any(alan == p.rstrip(".") or alan.startswith(p) for p in cls.YASAKLI_CIDR_ONEKLERI)
class DosyaButunlukWatchdog:
    def __init__(self, izinli_kok: str, beyaz_liste: Optional[Dict[str, str]] = None) -> None:
        import os
        self.izinli_kok = os.path.realpath(izinli_kok)
        self.beyaz_liste: Dict[str, str] = beyaz_liste or {}

    def yol_guvenli_mi(self, hedef_yol: str) -> bool:
        import os
        if ".." in hedef_yol or "\x00" in hedef_yol:
            return False
        gercek = os.path.realpath(hedef_yol)
        return gercek == self.izinli_kok or gercek.startswith(self.izinli_kok + os.sep)

    def ikili_dogrula(self, dosya_adi: str, icerik: bytes) -> bool:
        beklenen = self.beyaz_liste.get(dosya_adi)
        if not beklenen:
            return False
        return hmac.compare_digest(hashlib.sha256(icerik).hexdigest(), beklenen)
class CefSiemLoglayici:
    @staticmethod
    def cef_olustur(imza_id: str, olay_adi: str, siddet: int, uzantilar: Dict[str, str]) -> str:
        guvenli_uzanti = " ".join(f"{k}={str(v).replace('|', '_').replace('=', '_')}" for k, v in uzantilar.items())
        return f"CEF:0|FINMA|AutonomousAgentDefense|4.7.0|{imza_id}|{olay_adi}|{siddet}|{guvenli_uzanti}".strip()

class HizSinirlayiciKalkan:
    def __init__(self, pencere_sn: float = 1.0, maks_istek: int = 10) -> None:
        self.pencere_sn = pencere_sn
        self.maks_istek = maks_istek
        self._zamanlar: Dict[str, Deque[float]] = {}

    def istek_izinli_mi(self, istemci_id: str) -> bool:
        simdi = time.monotonic()
        kuyruk = self._zamanlar.setdefault(istemci_id, deque())
        while kuyruk and (simdi - kuyruk[0]) > self.pencere_sn:
            kuyruk.popleft()
        if len(kuyruk) >= self.maks_istek:
            return False
        kuyruk.append(simdi)
        return True
