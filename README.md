> **TURK SAVUNMA SANAYII HIBE BEYANI / TURKISH DEFENSE INDUSTRY ENDOWMENT**
> Bu proje, tasarimcisi **Epistemik Aksiyoloji Kuratoru (Engin Kalfa)** tarafindan **Turk Savunma Sanayiine** (SSB, TUSAS, ASELSAN, ROKETSAN, HAVELSAN, TUBITAK BILGEM) katkida bulunmak amaciyla gelistirilmekte olup, tamamlanan ve gelistirilecek tum asamalariyla birlikte kosulsuz ve karsiliksiz olarak Turk Savunma Sanayiine hibe edilecektir. Detaylar icin [LICENSE](./LICENSE) dosyasina bakiniz.
# FINMA Core — Autonomous Agent Defense, Biometric Reserve & Loopback AST Gateway (v5.1)

**Copyright (c) 2026 Engin Kalfa** (Chief Autonomous Systems Architect / Curator of Epistemic Axiology) — *All Rights Reserved.*

## Overview
**FINMA Core (v5.1)** is an independent, zero-dependency (`stdlib_compliant=True`) autonomous AI agent defense, cryptographic authorization, and `127.0.0.1` loopback AST security gateway engine.

## Core Modules (`v5.0` & `v5.1`)
* **`src/quarantine_engine_v51.py` (`QuarantineEngineV51`):** Autonomous threat isolation engine with progressive strike thresholds, TTL quarantine windows, and chained HMAC-SHA256 black-box seals.
* **`src/security_gateway_v51.py` (`FINMASecurityGatewayV51`):** Strict `127.0.0.1` loopback security server with NFKC Unicode normalization, multi-layer Base64/Hex/Reverse deobfuscation, and Python AST static inspection.
* **`src/finma_gateway_client.py` (`FINMAGatewayClientV51`):** Zero-dependency RAM/loopback socket client SDK for autonomous agents.
* **`src/biometric_reserve_v50.py` (`BiometricReserveVaultV50`):** HMAC-SHA256 single-use biometric operator reserve vault (`±30s` temporal drift protection).
* **`src/finma_v46_unified_enterprise.py` (`FinmaUnifiedEnterpriseEngine`):** Enterprise prompt-injection, SSRF egress, rate-limiting, and CEF SIEM (`4.7.2` parity) defense pipeline.

## License
Proprietary & Confidential. See [`LICENSE`](LICENSE) for full legal terms.

## KAAN x FINMA Core v5.3 (SIL Prototype)
* **Core pipeline (`kaan_core_skeleton.h/.c/.py`):** Fail-closed 5-stage gate (`BUS -> FINMA -> SENSOR_HMD -> IWB -> RCS`, `stage_mask = 0x1F`).
* **HMAC trace adapter (`kaan_core_adapter.py`):** Deterministic `evaluate_and_seal` trace with HMAC-SHA256 digest.
* **HAVSET/FRESEC RCS budget (`kaan_rcs_budget.h/.c`, `kaan_rcs_budget_bridge.py`, `kaan_rcs_budget_tab.py`):** X/Ku frontal `200`, S frontal `220`, other `250 milli`.
* **Synthetic thresholds:** Risk `<= 0.019` (`19 milli`), confidence `>= 0.985` (`985 milli`); `0.113` (`113 milli`) is rejected (`+94 milli`).
* **Portable demo (`kaan_v5_app.py` / `KAAN_FINMA_v5.exe`):** 5 tabs (`Sensor Fuzyon`, `IWB Kapisi`, `TULGAR HMD`, `HAVSET/FRESEC RCS`, `RTOS Bus & FDR`), SHA-256 prefix `1BF95E054F95`.

