# ARAYÜZ KONTROL BELGESİ (ICD) — MMU KAAN x FINMA CORE v5.2
**Belge Kodu:** ICD-KAAN-FINMA-2026-001 | **Sürüm:** 1.0  
**Mülkiyet:** Proprietary & Confidential — Copyright (c) 2026 Engin Kalfa. All Rights Reserved.

## 1. MİMARİ KONUMLANDIRMA VE ARINC 653 İZOLASYONU
FINMA Core v5.2 siber savunma ve epistemik aksiyoloji motoru, uçağın uçuş güvenliği kritik **DAL-A (Ana Uçuş Kontrol)** işlemcisinden fiziksel ve mantıksal olarak izole edilmiş ikincil görev bilgisayarında konumlanır.

| Aviyonik Seviye | Bölüm (Partition) | Erişim Yetkisi | Pilotlu KAAN Rolü | İnsansız 6. Nesil KAAN Rolü |
| :--- | :--- | :--- | :--- | :--- |
| **DAL-A** | `PART_DAL_A_FLIGHT_CTRL` | Salt Okunur (Tek Yönlü Veri Diyodu) | Dokunulmaz Uçuş Fiziği | Dokunulmaz Uçuş Fiziği |
| **DAL-B** | `PART_DAL_B_MISSION_CORE` | Okuma / Karantina / Görev İcrası | Siber Kalkan & HMAC Kara Kutu | Otonom Görev Komutanı (Link Loss Koruması) |
| **DAL-C** | `PART_DAL_C_TACTICAL_ADV` | Karar Destek Çıktısı | Kask / MFD Taktik Öneri | Pasif Yedek İzleme |

## 2. VERİ PAKETİ YAPISI (`IcdPacket_t` - 40 Bayt Statik Yapı)
* `packet_id` (`uint32_t`): Sıralı aviyonik çerçeve kimliği.
* `target_partition` (`enum`): Hedef ARINC 653 bölmesi.
* `write_request` (`bool`): `DAL-A` hedefine `true` gelirse donanım/yazılım seviyesinde anında `VERDICT_QUARANTINED (999)` üretilir.
* `sensor_fused_val` / `reference_val` (`double`): Sensör füzyonu ile referans değer farkı `T = 0.019` eşiğini aşarsa epistemik karantina tetiklenir.
* `gnss_integrity_score` (`double`): `< 0.85` durumunda GNSS Spoofing alarmı ve karantina uygulanır.
* `datalink_lost` (`bool`): İnsansız modda `true` olduğunda `Action 201` (Otonom Eve Dönüş ve Pasif Gizlenme) devreye girer.

## 3. RTOS UYUMLULUK GARANTİLERİ (TÜBİTAK BİLGEM GİS / VxWorks)
1. **Sıfır Dinamik Bellek (`0-Heap`):** `malloc`, `calloc` veya `free` çağrısı içermez; bellek taşması (memory leak) riski sıfırdır.
2. **Deterministik Yürütme Süresi (WCET):** Sabit döngüsüz karar ağacı sayesinde paket başına `< 10 mikrosaniye` tepki süresi sağlar.