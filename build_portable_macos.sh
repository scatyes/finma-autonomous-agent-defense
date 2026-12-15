#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

clang -dynamiclib -O2 -Wall -Wextra -std=c99 -fPIC \
  -o kaan_core_ext.dll \
  kaan_havset_fresec.c kaan_fdr_ring.c kaan_swarm_failover.c

python3 -m PyInstaller \
  --noconfirm --clean --onefile \
  --name kaan_suite_launcher_macos \
  --add-binary "kaan_core_ext.dll:." \
  --add-data "series_milli.txt:." \
  kaan_suite_launcher.py

./dist/kaan_suite_launcher_macos --audit
