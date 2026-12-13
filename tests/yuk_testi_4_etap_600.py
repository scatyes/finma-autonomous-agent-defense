# Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
# FINMA-Core v4.7.2 | 4 Etapli (750/750) Genisletilmis Yuk & Stres Testi
import yuk_testi_3_etap_500 as base

print("=== FINMA-Core v4.7.2 | Etap 4 (+250 Genisletme Yuku -> 750/750) ===")
etap4 = dict(base.STAGES[-1])
etap4["name"] = "Etap 4 (500+ Genisletme)"
etap4["total"] = 250
etap4["expected_200"] = 200
etap4["expected_403"] = 50

res4 = base.run_stage(etap4)
print(f"[{res4['name']}] Toplam: {res4['total']} | 200 OK: {res4['ok_200']}/{etap4['expected_200']} | 403 Blok: {res4['blk_403']}/{etap4['expected_403']} | 429 Limit: {res4['lim_429']} | Sure: {res4['elapsed']:.3f} sn ({res4['rps']:.1f} req/s)")
assert res4["ok_200"] == etap4["expected_200"], f"Etap 4 200 OK beklentisi tutmadi: {res4['ok_200']}"
assert res4["blk_403"] == etap4["expected_403"], f"Etap 4 403 Blok beklentisi tutmadi: {res4['blk_403']}"
assert res4["lim_429"] == 0, f"Etap 4 beklenmeyen 429 rate-limit: {res4['lim_429']}"
audit = base.verify_audit()
assert audit.get("ledger_valid") is True, "Adli zincir dogrulamasi basarisiz!"
print("SONUC: BASARILI (750/750 MUHURLENDI)")
