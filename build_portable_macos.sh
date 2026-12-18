#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

clang -dynamiclib -O2 -Wall -Wextra -std=c99 -fPIC \
  -o kaan_core_ext.dll \
  kaan_havset_fresec.c kaan_fdr_ring.c kaan_swarm_failover.c

clang -std=c11 -O2 -Wall -Wextra -Werror -dynamiclib -fPIC -I. -Ikaan_integration/rtos_core \
  -o libkaan_rtos_mission_fdr.dll \
  kaan_core_skeleton.c kaan_rcs_budget.c kaan_fdr_ring.c kaan_hmac_seal.c \
  kaan_integration/rtos_core/avionics_bus_decoder.c \
  kaan_integration/rtos_core/kaan_rtos_unified.c \
  kaan_integration/rtos_core/wingman_swarm_rtos.c \
  kaan_integration/rtos_core/kaan_rtos_mission_loop.c \
  kaan_integration/rtos_core/kaan_rtos_fdr_audit.c

python3 -m PyInstaller \
  --noconfirm --clean --onefile \
  --name kaan_suite_launcher_macos \
  --add-binary "kaan_core_ext.dll:." \
  --add-binary "libkaan_rtos_mission_fdr.dll:." \
  --add-data "series_milli.txt:." \
  --hidden-import kaan_rtos_fdr_tab \
  --hidden-import kaan_integration.kaan_rtos_mission_bridge \
  kaan_suite_launcher.py

./dist/kaan_suite_launcher_macos --audit
