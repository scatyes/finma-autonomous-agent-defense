# -*- coding: utf-8 -*-
import hashlib, hmac, json, os, platform, subprocess, sys, time, uuid

POC_SIGNING_SECRET = b"FINMA_CORE_V472_POC_SIL_MASTER_SEAL_2026_ENGIN_KALFA"
POC_TRIAL_DAYS = 15

def get_machine_hwid() -> str:
    raw_parts = [platform.node(), platform.machine(), str(uuid.getnode())]
    if os.name == "nt":
        try:
            out = subprocess.check_output(
                ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_ComputerSystemProduct).UUID"],
                stderr=subprocess.DEVNULL, timeout=3
            ).decode("utf-8", errors="ignore").strip()
            if out:
                raw_parts.append(out)
        except Exception:
            pass
    return hashlib.sha256("|".join(raw_parts).encode("utf-8")).hexdigest()[:32].upper()

def _sign_state(hwid: str, start_ts: float, last_seen_ts: float, expire_ts: float) -> str:
    msg = f"{hwid}|{start_ts:.2f}|{last_seen_ts:.2f}|{expire_ts:.2f}".encode("utf-8")
    return hmac.new(POC_SIGNING_SECRET, msg, hashlib.sha256).hexdigest()

def verify_poc_license(allowed_hwid: str = "", trial_days: int = POC_TRIAL_DAYS) -> dict:
    current_hwid = get_machine_hwid()
    if allowed_hwid and allowed_hwid.strip().upper() != current_hwid:
        raise PermissionError(f"[FINMA-POC-LOCK] Donanim uyumsuzlugu (HWID Mismatch). Makine HWID: {current_hwid}")

    seal_dir = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), ".finma_core_seal")
    os.makedirs(seal_dir, exist_ok=True)
    seal_file = os.path.join(seal_dir, "poc_v472.lic")

    now = time.time()
    if not os.path.exists(seal_file):
        expire_ts = now + (trial_days * 86400)
        sig = _sign_state(current_hwid, now, now, expire_ts)
        with open(seal_file, "w", encoding="utf-8") as f:
            json.dump({"hwid": current_hwid, "start_ts": now, "last_seen_ts": now, "expire_ts": expire_ts, "sig": sig}, f)
        return {"valid": True, "hwid": current_hwid, "days_left": trial_days}

    with open(seal_file, "r", encoding="utf-8") as f:
        state = json.load(f)

    expected_sig = _sign_state(state["hwid"], state["start_ts"], state["last_seen_ts"], state["expire_ts"])
    if not hmac.compare_digest(state.get("sig", ""), expected_sig):
        raise PermissionError("[FINMA-POC-LOCK] Lisans muhru bozulmus (Tamper Detected).")
    if state["hwid"] != current_hwid:
        raise PermissionError("[FINMA-POC-LOCK] Lisans dosyasi baska cihazdan kopyalanmis.")
    if now + 300 < state["last_seen_ts"]:
        raise PermissionError("[FINMA-POC-LOCK] Sistem saati geri alinmis (Clock Rollback Detected).")
    if now > state["expire_ts"]:
        raise PermissionError("[FINMA-POC-LOCK] 15 gunluk PoC suresi dolmustur. Iletisim: nmacore.contact@gmail.com")

    state["last_seen_ts"] = now
    state["sig"] = _sign_state(current_hwid, state["start_ts"], now, state["expire_ts"])
    with open(seal_file, "w", encoding="utf-8") as f:
        json.dump(state, f)

    return {"valid": True, "hwid": current_hwid, "days_left": round((state["expire_ts"] - now) / 86400, 1)}

if __name__ == "__main__":
    print(f"MACHINE_HWID={get_machine_hwid()}" if "--print-hwid" in sys.argv else verify_poc_license())
