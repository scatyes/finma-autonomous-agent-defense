$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
if (-not (Test-Path 'kaan_core_ext.dll')) {
    throw 'kaan_core_ext.dll bulunamadi; once build_core_ext.ps1 calistir.'
}
$pyArgs = @(
    '-m', 'PyInstaller',
    '--noconfirm',
    '--clean',
    '--onefile',
    '--name', 'kaan_suite_launcher',
    '--add-binary', 'kaan_core_ext.dll;.',
    'kaan_suite_launcher.py'
)
& python @pyArgs
if ($LASTEXITCODE -ne 0) { throw "PyInstaller hata: $LASTEXITCODE" }
$exe = 'dist\kaan_suite_launcher.exe'
if (-not (Test-Path $exe)) { throw "Eksik cikti: $exe" }
& $exe --audit
if ($LASTEXITCODE -ne 0) { throw "--audit hata: $LASTEXITCODE" }
