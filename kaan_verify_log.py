import json, sys
from pathlib import Path
from kaan_kizilelma_wingman import verify_jsonl
def audit_jsonl(log_path, strict_seq=False):
  target = Path(log_path)
  if not target.exists():
    return 2, {"path": str(target), "valid": False, "reason": "missing"}
  lines = [x for x in target.read_text(encoding="utf-8").splitlines() if x]
  valid = verify_jsonl(target)
  if valid and strict_seq:
    seqs = [int(json.loads(x)["fdr_seq"]) for x in lines]
    valid = seqs == list(range(1, len(seqs) + 1))
  seal = json.loads(lines[-1])["seal_hex"] if (valid and lines) else "00000000"
  return (0 if valid else 1), {"records": len(lines), "valid": valid, "final_seal": seal}
def main(argv=None):
  args = list(sys.argv[1:] if argv is None else argv)
  strict = "--strict-seq" in args
  files = [a for a in args if a != "--strict-seq"]
  if len(files) != 1:
    return 2
  code, rep = audit_jsonl(files[0], strict_seq=strict)
  print(json.dumps(rep))
  return code
if __name__ == "__main__":
  raise SystemExit(main())
