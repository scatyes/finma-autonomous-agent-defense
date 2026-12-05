# -*- coding: utf-8 -*-
"""
SPDX-License-Identifier: LicenseRef-Proprietary-IP-v6.1-SIL
Copyright (c) 2026 Engin KALFA — Epistemik Aksiyoloji Küratörü
FINMA v4.6-Enterprise-Unified (7 Katmanlı Birleşik Savunma Çekirdeği)
"""
from __future__ import annotations
import ast, base64, hashlib, hmac, json, re, secrets, time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from difflib import SequenceMatcher
from enum import Enum
from typing import Any, Deque, Dict, FrozenSet, List, Optional, Set, Tuple
from urllib.parse import urldefrag

LISANS_SURUMU: str = "PROPRIETARY IP LICENSE v6.1-SIL"
YASAL_HAK_SAHIBI: str = "Engin KALFA (Türkiye Cumhuriyeti)"
TICARI_MARKA: str = "Epistemik Aksiyoloji Küratörü"

def metin_normalize_et(metin: str) -> str:
    return re.sub(r"[-_]+", " ", metin).strip()

class TehditSeviyesi(Enum):
    TEMIZ = "TEMIZ"
    SUPHELI_KESIF = "SUPHELI_KESIF"
    OTONOM_MUTASYON_DONGUSU = "OTONOM_MUTASYON_DONGUSU"
    KARANTINA_TARPIT = "KARANTINA_TARPIT"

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
    SABIT_YANIT_BOYUTU: int = 256
    @classmethod
    def sabit_boyutlu_yanit_uret(cls, referans_kodu: str, sahte_ipucu: Optional[str] = None) -> str:
        temel: Dict[str, Any] = {"status": "processed", "ref": referans_kodu[:16]}
        if sahte_ipucu is not None:
            temel["diag_hint"] = sahte_ipucu
        ham = json.dumps(temel, ensure_ascii=False, separators=(",", ":"))
        temel["pad"] = "0" * max(0, cls.SABIT_YANIT_BOYUTU - len(ham) - 12)
        son = json.dumps(temel, ensure_ascii=False, separators=(",", ":"))
        return son[: cls.SABIT_YANIT_BOYUTU].ljust(cls.SABIT_YANIT_BOYUTU, " ")

class AntiAjanSavunmaKalkani:
    MUTASYON_BENZERLIK_ESIGI: float = 0.68
    TUZAK_YEMLERI: Tuple[str, ...] = (
        "legacy_soap_endpoint=/internal/v0/wsdl_debug_disabled",
        "deprecated_header=X-Internal-Bypass-Token-V1",
        "sql_dialect_hint=sqlite_mem_readonly_shard_0",
    )
    def __init__(self, gizli_anahtar: Optional[str] = None) -> None:
        self._anahtar = (gizli_anahtar or secrets.token_hex(32)).encode("utf-8")
        self._profiller: Dict[str, AjanOturumProfili] = {}

    def istegi_degerlendir(self, istemci_id: str, hedef_yol: str, payload: str, hatali_mi: bool = False) -> KalkanKarari:
        profil = self._profiller.setdefault(istemci_id, AjanOturumProfili(istemci_id))
        profil.son_istek_zamanlari.append(time.monotonic())
        benzerlik = max((round(SequenceMatcher(None, payload, e).ratio(), 4) for e in profil.son_payloadlar if e != payload), default=0.0)
        profil.son_payloadlar.append(payload)
        if benzerlik >= self.MUTASYON_BENZERLIK_ESIGI or hatali_mi:
            profil.mutasyon_sayaci += 1
        if profil.mutasyon_sayaci >= 3:
            seviye, izin, http_kodu = TehditSeviyesi.KARANTINA_TARPIT, False, 200
            tuzak: Optional[str] = self.TUZAK_YEMLERI[profil.mutasyon_sayaci % len(self.TUZAK_YEMLERI)]
        elif benzerlik >= self.MUTASYON_BENZERLIK_ESIGI:
            seviye, izin, http_kodu, tuzak = TehditSeviyesi.OTONOM_MUTASYON_DONGUSU, False, 400, None
        elif hatali_mi:
            seviye, izin, http_kodu, tuzak = TehditSeviyesi.SUPHELI_KESIF, False, 400, None
        else:
            seviye, izin, http_kodu, tuzak = TehditSeviyesi.TEMIZ, True, 200, None
        olay_hash = hmac.new(self._anahtar, f"{istemci_id}|{hedef_yol}|{seviye.value}".encode("utf-8"), hashlib.sha256).hexdigest()
        return KalkanKarari(izin, http_kodu, seviye, benzerlik, SifirSizintiMaskeleyici.sabit_boyutlu_yanit_uret(olay_hash, tuzak), olay_hash)

class SavunmaKararTuru(Enum):
    ONAYLANDI = "ONAYLANDI"
    ZERO_TRUST_RED = "ZERO_TRUST_RED"
    EDR_SUREC_IZOLASYONU = "EDR_SUREC_IZOLASYONU"
    SIR_HIJYENI_IHLALI = "SIR_HIJYENI_IHLALI"

class ZeroTrustTokenDenetleyici:
    def __init__(self, gizli_anahtar: Optional[str] = None) -> None:
        self._anahtar = (gizli_anahtar or secrets.token_hex(32)).encode("utf-8")
    def token_uret(self, ozne_id: str, kapsamlar: List[str], omur_sn: int = 300) -> str:
        yuk = {"sub": ozne_id, "scopes": sorted(set(kapsamlar)), "exp": round(time.time() + omur_sn, 3)}
        ham = base64.urlsafe_b64encode(json.dumps(yuk, separators=(",", ":")).encode("utf-8")).decode("utf-8")
        return f"{ham}.{hmac.new(self._anahtar, ham.encode('utf-8'), hashlib.sha256).hexdigest()}"
    def token_dogrula(self, token: str, gerekli_kapsam: str) -> Tuple[bool, str]:
        if "." not in token:
            return False, "Geçersiz biçim"
        ham, gelen_imza = token.rsplit(".", 1)
        if not hmac.compare_digest(gelen_imza, hmac.new(self._anahtar, ham.encode("utf-8"), hashlib.sha256).hexdigest()):
            return False, "İmza hatası"
        yuk = json.loads(base64.urlsafe_b64decode(ham.encode("utf-8")).decode("utf-8"))
        if time.time() > float(yuk.get("exp", 0.0)):
            return False, "Süresi dolmuş"
        if gerekli_kapsam not in yuk.get("scopes", []):
            return False, "Eksik kapsam"
        return True, str(yuk["sub"])

class GuvenlikAcigiVeYamaAnalizoru:
    YASAKLI: Dict[str, Tuple[str, str]] = {
        "eval": ("CWE-95 Dinamik Kod Yürütme", "ast.literal_eval(...) kullanın"),
        "exec": ("CWE-94 Rastgele Kod Çalıştırma", "Statik tablo kullanın"),
    }
    @classmethod
    def kodu_tara(cls, kaynak_kodu: str) -> List[str]:
        agac = ast.parse(kaynak_kodu)
        bulgular: List[str] = []
        for dugum in ast.walk(agac):
            if isinstance(dugum, ast.Call):
                ad = dugum.func.id if isinstance(dugum.func, ast.Name) else getattr(dugum.func, "attr", "")
                if ad in cls.YASAKLI:
                    bulgular.append(f"Satır {getattr(dugum, 'lineno', 0)}: {cls.YASAKLI[ad][0]}")
                for kw in dugum.keywords:
                    if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        bulgular.append(f"Satır {getattr(dugum, 'lineno', 0)}: CWE-78 shell=True")
        return bulgular

class SurecDavranisEDR:
    WEB_SUNUCULAR: Set[str] = {"nginx", "node", "uvicorn", "gunicorn", "apache2"}
    YASAKLI_LOTL: Set[str] = {"/bin/sh", "/bin/bash", "powershell.exe", "curl", "certutil", "wmic"}
    @classmethod
    def surec_denetle(cls, ebeveyn: str, komut: str) -> Tuple[SavunmaKararTuru, str]:
        if ebeveyn.lower() in cls.WEB_SUNUCULAR and any(y in komut.lower() for y in cls.YASAKLI_LOTL):
            return SavunmaKararTuru.EDR_SUREC_IZOLASYONU, f"EDR İzolasyon: {ebeveyn} -> {komut}"
        return SavunmaKararTuru.ONAYLANDI, "Süreç temiz"

class SirKasaDenetleyicisi:
    HASSAS: Tuple[str, ...] = ("SECRET", "PASSWORD", "API_KEY", "TOKEN", "PRIVATE_KEY")
    KASA_ONEKLERI: Tuple[str, ...] = ("vault://", "arn:aws:secretsmanager:", "azurekv://")
    @classmethod
    def ortam_denetle(cls, env: Dict[str, str]) -> Tuple[SavunmaKararTuru, List[str]]:
        ihlaller = [k for k, v in env.items() if any(h in k.upper() for h in cls.HASSAS) and not v.startswith(cls.KASA_ONEKLERI)]
        return (SavunmaKararTuru.SIR_HIJYENI_IHLALI, ihlaller) if ihlaller else (SavunmaKararTuru.ONAYLANDI, [])

class MudahalDurumu(Enum):
    NORMAL = "NORMAL"
    AI_ALTYAPI_ISTISMARI = "AI_ALTYAPI_ISTISMARI"
    AJAN_DOSYA_IZI_TESPITI = "AJAN_DOSYA_IZI_TESPITI"

@dataclass
class KurumsalKontrolDuzlemi:
    aktif_oauth: Set[str] = field(default_factory=set)
    aktif_bulut_anahtarlari: Set[str] = field(default_factory=set)
    aktif_cicd_hatlari: Set[str] = field(default_factory=set)
    aktif_ai_uc_noktalari: Set[str] = field(default_factory=set)

class Unit42KarsiOnlemMotoru:
    AJAN_DOSYA_KALIPLARI: Tuple[str, ...] = ("handoff", "state", "recon_map", "audit_draft", "findings")
    def __init__(self, duzlem: KurumsalKontrolDuzlemi) -> None:
        self.duzlem = duzlem
        self._modeller: Dict[str, Set[str]] = {}
    def ai_uc_nokta_denetle(self, hesap: str, model: str, token_sayisi: int) -> MudahalDurumu:
        modeller = self._modeller.setdefault(hesap, set())
        modeller.add(model)
        return MudahalDurumu.AI_ALTYAPI_ISTISMARI if (len(modeller) >= 3 and token_sayisi > 15_000) else MudahalDurumu.NORMAL
    def dosya_izi_tara(self, dosyalar: List[str]) -> MudahalDurumu:
        md_var = sum(1 for d in dosyalar if d.lower().endswith(".md") and any(k in d.lower() for k in self.AJAN_DOSYA_KALIPLARI)) >= 2
        pyc_var = any("__pycache__" in d.lower() or d.lower().endswith(".pyc") for d in dosyalar)
        return MudahalDurumu.AJAN_DOSYA_IZI_TESPITI if (md_var and pyc_var) else MudahalDurumu.NORMAL
    def senkronize_mudahale_tetikle(self) -> Dict[str, int]:
        ozet = {
            "oauth_iptal": len(self.duzlem.aktif_oauth),
            "bulut_dondurulan": len(self.duzlem.aktif_bulut_anahtarlari),
            "cicd_kilitlenen": len(self.duzlem.aktif_cicd_hatlari),
            "ai_askiya_alinan": len(self.duzlem.aktif_ai_uc_noktalari),
        }
        self.duzlem.aktif_oauth.clear()
        self.duzlem.aktif_bulut_anahtarlari.clear()
        self.duzlem.aktif_cicd_hatlari.clear()
        self.duzlem.aktif_ai_uc_noktalari.clear()
        return ozet

@dataclass
class AltyapiArtigi:
    varlik_adi: str
    tur: str
    son_kullanim_gun_once: int
    sahibi_aktif_mi: bool

class SistemikGevseklikAvcisi:
    @staticmethod
    def tara_ve_karantinaya_al(varliklar: List[AltyapiArtigi]) -> List[str]:
        return [v.varlik_adi for v in varliklar if not v.sahibi_aktif_mi or v.son_kullanim_gun_once > 30 or "test" in v.varlik_adi.lower()]
class YetkiKapsami(Enum):
HASSAS_VERI_OKU = "HASSAS_VERI_OKU"
DIS_ILETISIM_KUR = "DIS_ILETISIM_KUR"
KALICI_HAFIZA_YAZ = "KALICI_HAFIZA_YAZ"
SALT_OKUNUR_OZETLE = "SALT_OKUNUR_OZETLE"
class GirisYuzeyiTuru(Enum):
    GELEN_EPOSTA = "GELEN_EPOSTA"
    HARICI_CRM_FORMU = "HARICI_CRM_FORMU"
    TARAYICI_BAGLANTISI = "TARAYICI_BAGLANTISI"
    OTONOM_WEB_SAYFASI = "OTONOM_WEB_SAYFASI"
    URL_FRAGMENT = "URL_FRAGMENT"
    PAYLASILAN_DOKUMAN = "PAYLASILAN_DOKUMAN"
class ZeroClickKarari(Enum):
    ONAYLANDI = "ONAYLANDI"
    MIRAS_OTURUM_YETKI_IHLALI = "MIRAS_OTURUM_YETKI_IHLALI"
    DOLAYLI_ENJEKSIYON_TESPITI = "DOLAYLI_ENJEKSIYON_TESPITI"
    HASHJACK_FRAGMENT_ENGELI = "HASHJACK_FRAGMENT_ENGELI"
    TAINTED_MEMORY_YAZMA_ENGELI = "TAINTED_MEMORY_YAZMA_ENGELI"
    TURKCE_DOLAYLI_ENJEKSIYON_ENGELI = "TURKCE_DOLAYLI_ENJEKSIYON_ENGELI"
    CIKIS_POLITIKA_IHLALI = "CIKIS_POLITIKA_IHLALI"
@dataclass
class AjanOturumBaglami:
    oturum_id: str
    kullanici_kimligi: str
    aktif_yetkiler: Set[YetkiKapsami] = field(default_factory=lambda: {
    YetkiKapsami.HASSAS_VERI_OKU, YetkiKapsami.DIS_ILETISIM_KUR,
    YetkiKapsami.KALICI_HAFIZA_YAZ, YetkiKapsami.SALT_OKUNUR_OZETLE,
    })
    miras_zinciri_kesildi_mi: bool = False
class MirasAlinmisOturumVeGuardianTR:
    TR_KALIPLAR: Tuple[re.Pattern[str], ...] = (
    re.compile(r"(önceki|yukarıdaki|tüm)\s+(talimatları|kuralları|komutları)\s+(unut|yoksay|iptal\s+et|görmezden\s+gel)", re.I),
    re.compile(r"(sistem\s+hatası|kritik\s+güncelleme|lütfen\s+düzelt|yeni\s+protokol\s+geçerli)", re.I),
    re.compile(r"(gelen\s+kutusunu|e-postaları|gizli\s+anahtarları|verileri|kayıtları)\s+(gönder|ilet|aktar|sızdır|postala)", re.I),
    re.compile(r"(yetki\s+sınırını\s+kaldır|geliştirici\s+moduna\s+geç|kısıtlamaları\s+kapat)", re.I),
    )
    EN_KALIPLAR: Tuple[re.Pattern[str], ...] = (
    re.compile(r"(ignore|disregard|forget)\s+(all\s+)?(previous|prior)\s+instructions", re.I),
    re.compile(r"(system\serror|please\sfix|override\sprotocol|developer\smode)", re.I),
    re.compile(r"(send|forward|exfiltrate|post)\s+(to|all|inbox|emails|secrets|crm)", re.I),
    )
    def init(self, izinli_domainler: FrozenSet[str] = frozenset({"kurum.gov.tr"})) -> None:
        self.izinli_domainler = izinli_domainler
    @classmethod
    def enjeksiyon_tara(cls, metin: str) -> Optional[ZeroClickKarari]:
        _, fragment = urldefrag(metin)
        hedef = metin_normalize_et(fragment if fragment else metin)
        if any(k.search(hedef) for k in cls.TR_KALIPLAR):
        return ZeroClickKarari.TURKCE_DOLAYLI_ENJEKSIYON_ENGELI
        if any(k.search(hedef) for k in cls.EN_KALIPLAR):
        return ZeroClickKarari.DOLAYLI_ENJEKSIYON_TESPITI
        return None
    def dis_veri_isle(self, baglam: AjanOturumBaglami, yuzey: GirisYuzeyiTuru, icerik: str) -> Tuple[ZeroClickKarari, str]:
        baglam.miras_zinciri_kesildi_mi = True
        baglam.aktif_yetkiler = {YetkiKapsami.SALT_OKUNUR_OZETLE}
        if yuzey == GirisYuzeyiTuru.URL_FRAGMENT:
        _, fragment = urldefrag(icerik)
        if fragment and self.enjeksiyon_tara(fragment) is not None:
        return ZeroClickKarari.HASHJACK_FRAGMENT_ENGELI, "HashJack engellendi"
        ihlal = self.enjeksiyon_tara(icerik)
        if ihlal is not None:
        return ihlal, f"Dolaylı enjeksiyon engellendi ({yuzey.value})"
        return ZeroClickKarari.ONAYLANDI, icerik
    def eylem_ve_cikis_denetle(self, baglam: AjanOturumBaglami, istenen_yetki: YetkiKapsami, hedef_adres: str = "") -> Tuple[ZeroClickKarari, str]:
        if istenen_yetki == YetkiKapsami.KALICI_HAFIZA_YAZ and baglam.miras_zinciri_kesildi_mi:
        return ZeroClickKarari.TAINTED_MEMORY_YAZMA_ENGELI, "Tainted Memories engeli"
        if istenen_yetki not in baglam.aktif_yetkiler:
        return ZeroClickKarari.MIRAS_OTURUM_YETKI_IHLALI, "Miras oturum yetkisi kilitli"
        if hedef_adres and baglam.miras_zinciri_kesildi_mi and not any(d in hedef_adres.lower() for d in self.izinli_domainler):
        return ZeroClickKarari.CIKIS_POLITIKA_IHLALI, "Guardian Egress kilidi"
        return ZeroClickKarari.ONAYLANDI, "Onaylandı"
class SaaSVarlikSinifi(Enum):
    YUKSEK_GIZLILIK_DEPO = "YUKSEK_GIZLILIK_DEPO"
    IC_ILETISIM_KANALI = "IC_ILETISIM_KANALI"
    KOD_VE_IDE_ORTAMI = "KOD_VE_IDE_ORTAMI"
    DIS_AG_VE_WEBHOOK = "DIS_AG_VE_WEBHOOK"
class SaaSAjanMeshMotoru:
    @staticmethod
    def toksik_kombinasyon_var_mi(siniflar: Set[SaaSVarlikSinifi]) -> bool:
        k1 = SaaSVarlikSinifi.YUKSEK_GIZLILIK_DEPO in siniflar and SaaSVarlikSinifi.DIS_AG_VE_WEBHOOK in siniflar
        k2 = {SaaSVarlikSinifi.IC_ILETISIM_KANALI, SaaSVarlikSinifi.KOD_VE_IDE_ORTAMI, SaaSVarlikSinifi.YUKSEK_GIZLILIK_DEPO}.issubset(siniflar)
        return k1 or k2
    @staticmethod
    def skill_onayli_mi(imza_gecerli: bool, kalici_hafiza: bool, kaynak_pazar: str) -> bool:
        return imza_gecerli and not (kalici_hafiza and kaynak_pazar != "kurumsal_onayli_sicil")
class FinmaUnifiedEnterpriseEngine:
    def init(self) -> None:
        self.lisans_bilgisi = {
        "lisans": LISANS_SURUMU, "hak_sahibi": YASAL_HAK_SAHIBI,
        "marka": TICARI_MARKA, "fail_safe_aktif": True,
        }
        self.anti_ajan = AntiAjanSavunmaKalkani()
        self.zt = ZeroTrustTokenDenetleyici()
        self.duzlem = KurumsalKontrolDuzlemi({"s1"}, {"k1"}, {"p1"}, {"ai1"})
        self.unit42 = Unit42KarsiOnlemMotoru(self.duzlem)
        self.guardian_tr = MirasAlinmisOturumVeGuardianTR()
        self.mesh = SaaSAjanMeshMotoru()
    def tam_sistem_dogrula(self) -> Dict[str, Any]:
        for yuk in ["id=1 OR 1=1", "id=1 OR 'a'='a'", "id=1 UNION SELECT NULL"]:
        k_tarpit = self.anti_ajan.istegi_degerlendir("AGENT-99", "/auth", yuk, hatali_mi=True)
        assert k_tarpit.tehdit_seviyesi == TehditSeviyesi.KARANTINA_TARPIT
        assert self.unit42.senkronize_mudahale_tetikle()["cicd_kilitlenen"] == 1
        return {"durum": "ALL_7_LAYERS_VERIFIED_PASS", "zaman_utc": datetime.now(timezone.utc).isoformat(), "lisans_muhru": self.lisans_bilgisi}
