param([string]$TargetHWID = "")
$ErrorActionPreference = "Stop"
pip install --quiet --upgrade pyarmor pyinstaller

@"
import os, sys
from poc_armor_guard import verify_poc_license, get_machine_hwid
from finma_enterprise_gateway import sunucuyu_baslat

if __name__ == "__main__":
    if "--print-hwid" in sys.argv:
        print(f"FINMA-Core HWID: {get_machine_hwid()}")
        sys.exit(0)
    info = verify_poc_license(allowed_hwid="$TargetHWID", trial_days=15)
    print(f"[FINMA-Core PoC Aktif] HWID={info['hwid']} | Kalan Sure: {info['days_left']} gun")
    sunucuyu_baslat()
"@ | Set-Content -Path "src\poc_entrypoint.py" -Encoding UTF8

if (Test-Path "dist_obf") { Remove-Item -Recurse -Force "dist_obf" }
python -m pyarmor.cli gen -O dist_obf src\poc_entrypoint.py src\finma_enterprise_gateway.py src\finma_v46_unified_enterprise.py src\multilingual_shield.py src\poc_armor_guard.py
python -m PyInstaller --onefile --clean --name "FINMA_Core_v4.7.2_PoC" --paths "dist_obf" "dist_obf\poc_entrypoint.py"
Write-Host "[TAMAMLANDI] Zirhli musteri paketi hazir: dist\FINMA_Core_v4.7.2_PoC.exe" -ForegroundColor Green
