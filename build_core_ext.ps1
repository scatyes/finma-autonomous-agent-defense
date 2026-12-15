$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root
$sources = @(
  'kaan_havset_fresec.c',
  'kaan_fdr_ring.c',
  'kaan_swarm_failover.c'
)
gcc -shared -O2 -Wall -Wextra -std=c99 -o kaan_core_ext.dll @sources
if ($LASTEXITCODE -ne 0) { throw "gcc hatasi ($LASTEXITCODE)" }
python -c "import kaan_core_ext_bridge as b; assert b.native_available()"
if ($LASTEXITCODE -ne 0) { throw "DLL yukleme hatasi" }
python kaan_suite_launcher.py --audit
if ($LASTEXITCODE -ne 0) { throw "launcher --audit hatasi" }
python -m unittest discover -p "test_*.py"
if ($LASTEXITCODE -ne 0) { throw "unittest hatasi" }
$dirty = git status --short
if ($dirty) { Write-Output $dirty }
