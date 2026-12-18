#!/usr/bin/env python3
"""
KAAN x FINMA Core - Raspberry Pi Pico USB Serial HIL Bridge
Sifir harici bagimlilikla (stdlib) calisir; pyserial varsa donanima, yoksa yerel
deterministik HIL dogrulama moduna duser.
"""
from dataclasses import dataclass
import sys


@dataclass(frozen=True)
class PicoHilFrame:
    bus_w0: int
    bus_w1: int
    bus_w2: int
    arinc429_word: int
    risk_milli: int
    confidence_milli: int
    rcs_milli: int

    def to_wire_command(self) -> str:
        return (
            f"CYCLE {self.bus_w0:04X} {self.bus_w1:04X} {self.bus_w2:04X} "
            f"{self.arinc429_word:08X} {self.risk_milli} {self.confidence_milli} {self.rcs_milli}"
        )


def build_nominal_a429(label: int = 0x10, data: int = 0x555, ssm: int = 3) -> int:
    word = (label & 0xFF) | ((data & 0x7FFFF) << 10) | ((ssm & 0x03) << 29)
    ones = bin(word).count("1")
    if ones % 2 == 0:
        word |= 1 << 31
    return word


def evaluate_local_hil_reference(frame: PicoHilFrame) -> dict:
    approved = (
        frame.bus_w1 != 0xDEAD
        and frame.risk_milli <= 19
        and frame.confidence_milli >= 985
        and frame.rcs_milli <= 250
    )
    return {
        "approved": 1 if approved else 0,
        "gpio": 1 if approved else 0,
        "wire": frame.to_wire_command(),
    }


def send_to_pico_serial(port: str, frame: PicoHilFrame, baudrate: int = 115200) -> str:
    try:
        import serial  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Donanim baglantisi icin 'pip install pyserial' gerekli.") from exc

    with serial.Serial(port, baudrate=baudrate, timeout=1.5) as ser:
        cmd = frame.to_wire_command() + "\n"
        ser.write(cmd.encode("ascii"))
        ser.flush()
        return ser.readline().decode("utf-8", errors="replace").strip()


def _self_test() -> int:
    cmd_word = (5 << 11) | (1 << 10) | (2 << 5) | 1
    sts_word = 5 << 11
    a429_ok = build_nominal_a429()

    nominal = PicoHilFrame(cmd_word, 0x2468, sts_word, a429_ok, 8, 992, 180)
    high_risk = PicoHilFrame(cmd_word, 0x2468, sts_word, a429_ok, 113, 992, 180)
    low_conf = PicoHilFrame(cmd_word, 0x2468, sts_word, a429_ok, 8, 860, 180)

    r_nom = evaluate_local_hil_reference(nominal)
    r_risk = evaluate_local_hil_reference(high_risk)
    r_conf = evaluate_local_hil_reference(low_conf)

    assert r_nom["approved"] == 1 and r_nom["gpio"] == 1
    assert r_risk["approved"] == 0 and r_risk["gpio"] == 0
    assert r_conf["approved"] == 0 and r_conf["gpio"] == 0
    print("PICO_HIL_BRIDGE_OK:", r_nom["wire"])
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1].upper().startswith("COM"):
        cmd_w = (5 << 11) | (1 << 10) | (2 << 5) | 1
        sts_w = 5 << 11
        f = PicoHilFrame(cmd_w, 0x2468, sts_w, build_nominal_a429(), 8, 992, 180)
        print(send_to_pico_serial(sys.argv[1], f))
    else:
        raise SystemExit(_self_test())
