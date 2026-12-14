import subprocess, shutil
from pathlib import Path

rtos_dir = Path(__file__).resolve().parent
bench_c = rtos_dir / "rtos_benchmark.c"
exe_out = rtos_dir / "rtos_benchmark.exe"

gcc = shutil.which("gcc") or shutil.which("clang")
if gcc:
    subprocess.run([gcc, "-O2", str(bench_c), "-o", str(exe_out), "-lm"], check=True)
    subprocess.run([str(exe_out)], check=True)
else:
    print("[BILGI] Yerel C derleyicisi (gcc/clang) kurulu degil; RTOS C kaynak kodlari hedef derleyici (GCC/ARM/GİS) icin hazir.")