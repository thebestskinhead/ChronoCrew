import pytest
from schedule.domain import ScheduleAllocator
from schedule.model import PersonVO, ShiftCounterVO

def test_allocate_equal_count():
    p = [PersonVO(id=i, name=f"p{i}") for i in range(4)]
    c = {i: ShiftCounterVO(person_id=i, count=0) for i in range(4)}
    # 需要 2 人，应该随机出 2 个
    res = ScheduleAllocator.allocate(2, p, c)
    assert len(res) == 2
    assert set(res).issubset({0, 1, 2, 3})

def test_allocate_candidate_insufficient():
    p = [PersonVO(id=1, name="solo")]
    c = {1: ShiftCounterVO(person_id=1, count=99)}
    res = ScheduleAllocator.allocate(3, p, c)
    assert res == [1]          # 不足则全收