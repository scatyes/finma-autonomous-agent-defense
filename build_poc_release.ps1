param([string]$TargetHWID = "")
$ErrorActionPreference = "Stop"

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

# Tum src/*.py dosyalarindaki olasi UTF-8 BOM karakterlerini temizle
Get-ChildItem -Path "src\*.py" | ForEach-Object {
    $txt = [System.IO.File]::ReadAllText($_.FullName)
    [System.IO.File]::WriteAllText($_.FullName, $txt, $utf8NoBom)
}

# 1. Tam Surum Enterprise Entrypoint
$entCode = @"
# -*- coding: utf-8 -*-
from finma_enterprise_gateway import sunucuyu_baslat

if __name__ == "__main__":
    print("[FINMA-Core v4.7.2 Enterprise] Tam Surum Gateway Baslatiliyor...")
    sunucuyu_baslat()
"@
[System.IO.File]::WriteAllText("$PWD\src\enterprise_entrypoint.py", $entCode, $utf8NoBom)

# 2. 15 Gunluk Ticari PoC Entrypoint (TargetHWID bos ise ilk kurulan cihaza otomatik kilitlenir)
$pocCode = @"
# -*- coding: utf-8 -*-
import sys
from poc_armor_guard import verify_poc_license, get_machine_hwid
from finma_enterprise_gateway import sunucuyu_baslat

if __name__ == "__main__":
    if "--print-hwid" in sys.argv:
        print(f"FINMA-Core HWID: {get_machine_hwid()}")
        sys.exit(0)
    info = verify_poc_license(allowed_hwid="$TargetHWID", trial_days=15)
    print(f"[FINMA-Core 15-Gunluk Ticari PoC Aktif] HWID={info['hwid']} | Kalan Sure: {info['days_left']} gun")
    sunucuyu_baslat()
"@
[System.IO.File]::WriteAllText("$PWD\src\poc_entrypoint.py", $pocCode, $utf8NoBom)

Write-Host "[1/3] PyArmor ile cekirdek moduller karartiliyor..." -ForegroundColor Cyan
if (Test-Path "dist_obf") { Remove-Item -Recurse -Force "dist_obf" }
python -m pyarmor.cli gen -O dist_obf `
  src\enterprise_entrypoint.py `
  src\poc_entrypoint.py `
  src\poc_armor_guard.py `
  src\finma_enterprise_gateway.py `
  src\finma_v46_unified_enterprise.py `
  src\multilingual_shield.py

$hiddenArgs = @(
  "--hidden-import", "poc_armor_guard",
  "--hidden-import", "finma_enterprise_gateway",
  "--hidden-import", "finma_v46_unified_enterprise",
  "--hidden-import", "multilingual_shield",
  "--hidden-import", "hmac",
  "--hidden-import", "hashlib",
  "--hidden-import", "json",
  "--hidden-import", "ssl",
  "--hidden-import", "http.server",
  "--hidden-import", "dataclasses",
  "--hidden-import", "unicodedata",
  "--hidden-import", "uuid",
  "--hidden-import", "ipaddress",
  "--hidden-import", "urllib.parse",
  "--hidden-import", "secrets",
  "--hidden-import", "base64",
  "--hidden-import", "datetime",
  "--hidden-import", "platform",
  "--hidden-import", "subprocess"
)

Write-Host "[2/3] Tam Surum Enterprise .exe derleniyor..." -ForegroundColor Cyan
python -m PyInstaller --onefile --clean --name "FINMA_Core_v4.7.2_Enterprise" `
  --paths "dist_obf" `
  --add-data "dist_obf\pyarmor_runtime_000000;pyarmor_runtime_000000" `
  @hiddenArgs "dist_obf\enterprise_entrypoint.py"

Write-Host "[3/3] 15 Gunluk Ticari PoC .exe derleniyor..." -ForegroundColor Cyan
python -m PyInstaller --onefile --clean --name "FINMA_Core_v4.7.2_Commercial_PoC_15d" `
  --paths "dist_obf" `
  --add-data "dist_obf\pyarmor_runtime_000000;pyarmor_runtime_000000" `
  @hiddenArgs "dist_obf\poc_entrypoint.py"

Write-Host "`n[TAMAMLANDI] Her iki urun paketi dist\ altinda hazir:" -ForegroundColor Green
Get-ChildItem dist\*.exe | Select-Object Name, Length, LastWriteTime
