from __future__ import annotations

import hashlib
import hmac
import json
import os
import threading
import time
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional, Tuple

from finma_v46_unified_enterprise import (
    AdliGunlukZinciri,
    AgCikisVeSSRFKorumasi,
    AjanOturumBaglami,
    AntiAjanSavunmaKalkani,
    CefSiemLoglayici,
    FinmaUnifiedEnterpriseEngine,
    GirisYuzeyiTuru,
    HizSinirlayiciKalkan,
    MirasAlinmisOturumVeGuardianTR,
    ZeroClickKarari,
)


@dataclass
class B2BMusteriLisansi:
    musteri_id: str
    kurum_adi: str
    bitis_zamani: float
    gunluk_kota: int
    kullanilan_kota: int = 0


class KurumsalLisansYoneticisi:
    def __init__(self, master_secret: str) -> None:
        self._secret = master_secret.encode("utf-8")
        self._musteriler: Dict[str, B2BMusteriLisansi] = {}
        self._kilit = threading.Lock()

    def musteri_kaydet(self, musteri_id: str, kurum_adi: str, gun_suresi: int = 30, gunluk_kota: int = 10000) -> str:
        with self._kilit:
            bitis = time.time() + (gun_suresi * 86400)
            self._musteriler[musteri_id] = B2BMusteriLisansi(musteri_id, kurum_adi, bitis, gunluk_kota, 0)
            imza = hmac.new(self._secret, f"{musteri_id}|{kurum_adi}".encode("utf-8"), hashlib.sha256).hexdigest()[:24]
            return f"finma_live_{musteri_id}_{imza}"

    def anahtar_dogrula(self, api_key: str) -> Tuple[bool, str]:
        if not api_key or not api_key.startswith("finma_live_"):
            return False, "INVALID_KEY_FORMAT"
        parcalar = api_key.split("_")
        if len(parcalar) < 4:
            return False, "MALFORMED_KEY"
        musteri_id = "_".join(parcalar[2:-1])
        gelen_imza = parcalar[-1]
        with self._kilit:
            lisans = self._musteriler.get(musteri_id)
            if not lisans:
                return False, "UNKNOWN_TENANT"
            beklenen_imza = hmac.new(self._secret, f"{musteri_id}|{lisans.kurum_adi}".encode("utf-8"), hashlib.sha256).hexdigest()[:24]
            if not hmac.compare_digest(gelen_imza, beklenen_imza):
                return False, "INVALID_SIGNATURE"
            if time.time() > lisans.bitis_zamani:
                return False, "LICENSE_EXPIRED"
            if lisans.kullanilan_kota >= lisans.gunluk_kota:
                return False, "QUOTA_EXCEEDED"
            lisans.kullanilan_kota += 1
            return True, lisans.kurum_adi


class FinmaEnterpriseGatewayContext:
    def __init__(self, master_secret: str, ledger_path: Optional[str] = None) -> None:
        self.engine = FinmaUnifiedEnterpriseEngine()
        self.lisans_yoneticisi = KurumsalLisansYoneticisi(master_secret)
        self.kalkan = AntiAjanSavunmaKalkani(key=master_secret)
        self.guardian = MirasAlinmisOturumVeGuardianTR()
        self.rate_limiter = HizSinirlayiciKalkan(pencere_sn=1.0, maks_istek=100)
        self.zincir = AdliGunlukZinciri(dosya_yolu=ledger_path)


def gateway_handler_uret(ctx: FinmaEnterpriseGatewayContext):
    class FinmaGatewayHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _json_yanit(self, kod: int, veri: Dict[str, Any]) -> None:
            govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
            self.send_response(kod)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(govde)))
            self.end_headers()
            self.wfile.write(govde)

        def _yetki_kontrol(self) -> Tuple[bool, str]:
            api_key = self.headers.get("X-FINMA-API-Key", "")
            ok, mesaj = ctx.lisans_yoneticisi.anahtar_dogrula(api_key)
            if not ok:
                durum = 429 if mesaj == "QUOTA_EXCEEDED" else 401
                self._json_yanit(durum, {"allowed": False, "reason": mesaj})
                return False, mesaj
            return True, mesaj

        def do_GET(self) -> None:
            if self.path == "/health":
                self._json_yanit(200, {"status": "HEALTHY", "license_seal": ctx.engine.lisans_bilgisi})
                return
            if self.path == "/v1/audit/verify":
                ok, kurum = self._yetki_kontrol()
                if not ok:
                    return
                self._json_yanit(200, {"tenant": kurum, "ledger_valid": ctx.zincir.zincir_gecerli_mi(), "total_events": len(ctx.zincir._kayitlar)})
                return
            self._json_yanit(404, {"error": "NOT_FOUND"})

        def do_POST(self) -> None:
            ok, kurum = self._yetki_kontrol()
            if not ok:
                return
            uzunluk = int(self.headers.get("Content-Length", "0"))
            ham = self.rfile.read(uzunluk).decode("utf-8") if uzunluk > 0 else "{}"
            try:
                veri = json.loads(ham)
            except json.JSONDecodeError:
                self._json_yanit(400, {"allowed": False, "reason": "INVALID_JSON"})
                return

            if self.path == "/v1/inspect":
                ajan_id = str(veri.get("agent_id", "default-agent"))
                payload = str(veri.get("payload", ""))
                if not ctx.rate_limiter.istek_izinli_mi(f"{kurum}:{ajan_id}"):
                    self._json_yanit(429, {"allowed": False, "reason": "RATE_LIMIT_EXCEEDED"})
                    return

                kalkan_karar = ctx.kalkan.istegi_degerlendir(f"{kurum}:{ajan_id}", "/v1/inspect", payload, False)
                oturum = AjanOturumBaglami(ajan_id, kurum)
                guard_karar, dil = ctx.guardian.dis_veri_isle(oturum, GirisYuzeyiTuru.GELEN_EPOSTA, payload)

                izinli = kalkan_karar.izin_verildi_mi and (guard_karar == ZeroClickKarari.ONAYLANDI)
                sebep = "APPROVED" if izinli else (guard_karar.value if guard_karar != ZeroClickKarari.ONAYLANDI else kalkan_karar.tehdit_seviyesi.value)
                cef = CefSiemLoglayici.cef_olustur("SIG-GW-INSPECT", sebep, 2 if izinli else 9, {"tenant": kurum, "agent": ajan_id})
                ledger_hash = ctx.zincir.olay_ekle(sebep, cef)

                self._json_yanit(200 if izinli else 403, {
                    "allowed": izinli,
                    "decision": sebep,
                    "language_layer": dil,
                    "masked_response": kalkan_karar.maskelenmis_govde,
                    "ledger_hash": ledger_hash,
                    "cef_telemetry": cef,
                })
                return

            if self.path == "/v1/egress-check":
                hedef_url = str(veri.get("url", ""))
                guvenli = AgCikisVeSSRFKorumasi.hedef_guvenli_mi(hedef_url)
                sebep = "EGRESS_ALLOWED" if guvenli else "SSRF_EGRESS_BLOCKED"
                ledger_hash = ctx.zincir.olay_ekle(sebep, f"{kurum}|{hedef_url[:64]}")
                self._json_yanit(200 if guvenli else 403, {"allowed": guvenli, "decision": sebep, "ledger_hash": ledger_hash})
                return

            self._json_yanit(404, {"error": "NOT_FOUND"})

    return FinmaGatewayHandler


def sunucuyu_baslat(host: str = "127.0.0.1", port: int = 8443, master_secret: Optional[str] = None) -> None:
    secret = master_secret or os.environ.get("FINMA_MASTER_SECRET", "finma_poc_master_key_2026")
    ctx = FinmaEnterpriseGatewayContext(master_secret=secret, ledger_path="finma_gateway_audit.jsonl")
    demo_key = ctx.lisans_yoneticisi.musteri_kaydet("swiss_poc_01", "SwissBank_POC_Tenant", gun_suresi=90, gunluk_kota=50000)
    print(f"[FINMA v4.6.1 Gateway] Listening on http://{host}:{port}")
    print(f"[POC Tenant API Key]   {demo_key}")
    server = ThreadingHTTPServer((host, port), gateway_handler_uret(ctx))
    server.serve_forever()


if __name__ == "__main__":
    sunucuyu_baslat()