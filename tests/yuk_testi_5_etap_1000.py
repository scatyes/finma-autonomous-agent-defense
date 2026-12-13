# Copyright (c) 2026 Engin Kalfa. All Rights Reserved.
# FINMA-Core v4.7.2 | 5 Etapli (1000/1000) Tam Kapasite Yuk & Stres Testi
import yuk_testi_3_etap_500 as base

print("=== FINMA-Core v4.7.2 | Etap 5 (+250 Tam Kapasite Yuku -> 1000/1000) ===")
etap5 = dict(base.STAGES[-1])
etap5["name"] = "Etap 5 (750 -> 1000 Tam Kapasite)"
etap5["total"] = 250
etap5["expected_200"] = 200
etap5["expected_403"] = 50

res5 = base.run_stage(etap5)
print(f"[{res5['name']}] Toplam: {res5['total']} | 200 OK: {res5['ok_200']}/{etap5['expected_200']} | 403 Blok: {res5['blk_403']}/{etap5['expected_403']} | 429 Limit: {res5['lim_429']} | Sure: {res5['elapsed']:.3f} sn ({res5['rps']:.1f} req/s)")
assert res5["ok_200"] == etap5["expected_200"], f"Etap 5 200 OK beklentisi tutmadi: {res5['ok_200']}"
assert res5["blk_403"] == etap5["expected_403"], f"Etap 5 403 Blok beklentisi tutmadi: {res5['blk_403']}"
assert res5["lim_429"] == 0, f"Etap 5 beklenmeyen 429 rate-limit: {res5['lim_429']}"
audit = base.verify_audit()
assert audit.get("ledger_valid") is True, "Adli zincir dogrulamasi basarisiz!"
print("SONUC: BASARILI (1000/1000 MUHURLENDI)")
