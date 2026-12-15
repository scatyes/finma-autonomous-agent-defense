import subprocess
import sys
from pathlib import Path

p = Path("series_milli.txt")
vals = [int(x) for x in p.read_text(encoding="utf-8").replace(",", " ").split() if x.strip()]
if len(sys.argv) > 1:
    raw = float(sys.argv[1].replace(",", "."))
    val = round(raw * 1000) if 0 < raw < 1 else round(raw)
    vals.append(val)
    p.write_text(",".join(str(v) for v in vals) + "\n", encoding="utf-8")
print(len(vals), sum(vals), sum(vals)//len(vals), sum(1 for v in vals if v <= 250), sum(1 for v in vals if v >= 400), vals[-10:])
subprocess.run([sys.executable, "-m", "unittest", "discover", "-q"], check=True)
