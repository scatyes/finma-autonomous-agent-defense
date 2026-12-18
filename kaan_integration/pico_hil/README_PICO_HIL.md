KAAN x FINMA Core - Raspberry Pi Pico HIL (Hardware-in-the-Loop) Kilavuzu
========================================================================
Tasarimci / Epistemik Aksiyoloji Kuratoru: Engin Kalfa
Hibe Kapsami: SSB, TUSAS, ASELSAN, ROKETSAN, HAVELSAN, TUBITAK BILGEM (Kosulsuz & Karsiliksiz)

1. Donanim Ozeti:
- Hedef Kart: Raspberry Pi Pico (RP2040 / RP2350)
- Deterministik Karar Kapisi: risk <= 19 milli (0.019), guven >= 985 milli (0.985), RCS <= 250 milli
- Fiziksel Fail-Closed Kilit (GP25): Yalnizca MISSION_OK + FDR_AUDIT_OK durumunda HIGH (1) olur; hata/risk durumlarinda LOW (0) kilitlenir.

2. Pazartesi Kurulum Adimlari:
- Pico SDK dizininden pico_sdk_import.cmake dosyasini kaan_integration/pico_hil/ icine kopyalayin.
- Derleme: mkdir build && cd build && cmake .. -DPICO_BOARD=pico && make -j4
- Olusan kaan_finma_pico_hil.uf2 dosyasini BOOTSEL modundaki Pico surucusune surukleyip birakin.
- PC uzerinden USB seri port (COMx) ile test edin: python kaan_integration/pico_hil/pico_hil_bridge.py COM3
