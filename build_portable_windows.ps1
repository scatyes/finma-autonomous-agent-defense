$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
if (-not (Test-Path 'kaan_core_ext.dll')) {
    throw 'kaan_core_ext.dll bulunamadi; once build_core_ext.ps1 calistir.'
}
$rtosSources = @(
    'kaan_core_skeleton.c',
    'kaan_rcs_budget.c',
    'kaan_fdr_ring.c',
    'kaan_hmac_seal.c',
    'kaan_integration/rtos_core/avionics_bus_decoder.c',
    'kaan_integration/rtos_core/kaan_rtos_unified.c',
    'kaan_integration/rtos_core/wingman_swarm_rtos.c',
    'kaan_integration/rtos_core/kaan_rtos_mission_loop.c',
    'kaan_integration/rtos_core/kaan_rtos_fdr_audit.c'
)
& gcc -std=c11 -O2 -Wall -Wextra -Werror -shared -I. -Ikaan_integration/rtos_core @rtosSources -o libkaan_rtos_mission_fdr.dll
if ($LASTEXITCODE -ne 0) { throw "RTOS DLL derleme hata: $LASTEXITCODE" }
$pyArgs = @(
    '-m', 'PyInstaller',
    '--noconfirm',
    '--clean',
    '--onefile',
    '--name', 'kaan_suite_launcher',
    '--add-binary', 'kaan_core_ext.dll;.',
    '--add-binary', 'libkaan_rtos_mission_fdr.dll;.',
    '--hidden-import', 'kaan_rtos_fdr_tab',
    '--hidden-import', 'kaan_integration.kaan_rtos_mission_bridge',
    'kaan_suite_launcher.py'
)
& python @pyArgs
if ($LASTEXITCODE -ne 0) { throw "PyInstaller hata: $LASTEXITCODE" }
$exe = 'dist\kaan_suite_launcher.exe'
if (-not (Test-Path $exe)) { throw "Eksik cikti: $exe" }
& $exe --audit
if ($LASTEXITCODE -ne 0) { throw "--audit hata: $LASTEXITCODE" }
