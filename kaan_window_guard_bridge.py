from dataclasses import dataclass

KAAN_WIN_CAP = 10
KAAN_WIN_MAX_RCS_MILLI = 250

@dataclass(frozen=True)
class WindowGuardSnapshot:
    capacity: int
    count: int
    samples: tuple[int, ...]
    rcs_pass_count: int
    rcs_reject_count: int

class WindowGuard:
    def __init__(self, capacity: int = KAAN_WIN_CAP) -> None:
        self.capacity = capacity
        self._slots: list[int] = [0] * capacity
        self.head = 0
        self.count = 0

    def push(self, value_milli: int) -> None:
        self._slots[self.head] = int(value_milli)
        self.head = (self.head + 1) % self.capacity
        if self.count < self.capacity:
            self.count += 1

    def ordered(self) -> tuple[int, ...]:
        if self.count == 0:
            return ()
        start = 0 if self.count < self.capacity else self.head
        return tuple(self._slots[(start + i) % self.capacity] for i in range(self.count))

    def rcs_pass_count(self) -> int:
        return sum(1 for v in self.ordered() if v <= KAAN_WIN_MAX_RCS_MILLI)

    def snapshot(self) -> WindowGuardSnapshot:
        items = self.ordered()
        passed = sum(1 for v in items if v <= KAAN_WIN_MAX_RCS_MILLI)
        return WindowGuardSnapshot(self.capacity, self.count, items, passed, len(items) - passed)
