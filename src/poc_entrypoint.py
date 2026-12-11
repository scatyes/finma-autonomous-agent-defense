# -*- coding: utf-8 -*-
import sys
from poc_armor_guard import verify_poc_license, get_machine_hwid
from finma_enterprise_gateway import sunucuyu_baslat

if __name__ == "__main__":
    if "--print-hwid" in sys.argv:
        print(f"FINMA-Core HWID: {get_machine_hwid()}")
        sys.exit(0)
    info = verify_poc_license(allowed_hwid="", trial_days=15)
    print(f"[FINMA-Core 15-Gunluk Ticari PoC Aktif] HWID={info['hwid']} | Kalan Sure: {info['days_left']} gun")
    sunucuyu_baslat()