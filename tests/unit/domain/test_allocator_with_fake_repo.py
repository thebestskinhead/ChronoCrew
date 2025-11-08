import random
from typing import Dict, List
import pytest
from schedule.domain import ScheduleAllocator
from schedule.domain.repo import IPersonRepo, ICounterRepo
from schedule.model import PersonVO, ShiftCounterVO

# ---------------- 内存 Fake ----------------
class FakePersonRepo(IPersonRepo):
    def __init__(self, data: Dict[int, str]) -> None:
        self._data = data

    def get(self, pid: int) -> PersonVO | None:
        name = self._data.get(pid)
        return PersonVO(id=pid, name=name) if name else None

    def list_available(self, week: int, weekday: int, period: int) -> List[PersonVO]:
        # 这里简化：全部返回
        return [PersonVO(id=pid, name=name) for pid, name in self._data.items()]

class FakeCounterRepo(ICounterRepo):
    def __init__(self) -> None:
        self._counter: Dict[int, int] = {}

    def get_dict(self, pids: List[int]) -> Dict[int, ShiftCounterVO]:
        return {pid: ShiftCounterVO(person_id=pid, count=self._counter.get(pid, 0)) for pid in pids}

    def incr(self, pid: int, delta: int = 1) -> None:
        self._counter[pid] = self._counter.get(pid, 0) + delta

# ---------------- 测试用例 ----------------
def test_allocate_equal_count():
    fake_p = FakePersonRepo({1: "A", 2: "B", 3: "C"})
    fake_c = FakeCounterRepo()
    candidates = [fake_p.get(pid) for pid in [1, 2, 3]]
    candidates = [p for p in candidates if p]
    selected = ScheduleAllocator.allocate(2, candidates, fake_c.get_dict([1, 2, 3]))
    assert len(selected) == 2
    assert set(selected).issubset({1, 2, 3})

def allocate_candidate_insufficient():
    fake_p = FakePersonRepo({10: "Only"})
    fake_c = FakeCounterRepo()
    candidates = [fake_p.get(10)]
    selected = ScheduleAllocator.allocate(3, candidates, fake_c.get_dict([10]))
    assert selected == [10]          # 不足则全收