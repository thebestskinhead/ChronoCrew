from __future__ import annotations
from dataclasses import dataclass
from schedule.model import (
    PersonVO, AvailabilityVO, ShiftCounterVO, ShiftRecordVO,
    PersonAvailability, Week, Period, Bitmap30
)

@dataclass(slots=True, frozen=True)
class Person:
    vo: PersonVO

@dataclass(slots=True, frozen=True)
class Availability:
    vo: AvailabilityVO

    def is_free_at(self, week: Week) -> bool:
        # 复用 model 里的工具函数
        from schedule.model.bitmap_tools import get_bmp
        return get_bmp(self.vo.free_weeks, week)

@dataclass(slots=True, frozen=True)
class ShiftCounter:
    vo: ShiftCounterVO

    def incr(self) -> ShiftCounter:
        return ShiftCounter(
            vo=ShiftCounterVO(person_id=self.vo.person_id, count=self.vo.count + 1)
        )