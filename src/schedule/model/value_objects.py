from __future__ import annotations
from dataclasses import dataclass
from typing import NewType

# --- 基础类型别名 ---
PersonId   = NewType("PersonId", int)
Week       = NewType("Week", int)        # 1..30
Weekday    = NewType("Weekday", int)     # 1..5
Period     = NewType("Period", int)     # 1..4
Bitmap30   = NewType("Bitmap30", int)   # 低 30 bit 有效

# --- 实体值对象 ---
@dataclass(slots=True, frozen=True)
class PersonVO:
    id: PersonId
    name: str

@dataclass(slots=True, frozen=True)
class AvailabilityVO:
    person_id: PersonId
    weekday: Weekday
    period: Period
    free_weeks: Bitmap30        # 位图：bit(w-1)=1 表示第 w 周无课

    def is_free_at(self, week: Week) -> bool:
        return (self.free_weeks & (1 << (week - 1))) != 0

@dataclass(slots=True, frozen=True)
class ShiftCounterVO:
    person_id: PersonId
    count: int                  # 已排次数

@dataclass(slots=True, frozen=True)
class ShiftRecordVO:
    week: Week
    weekday: Weekday
    period: Period
    person_id: PersonId
    id: int | None = None       # 数据库自增主键，None 表示尚未持久化

# --- 排班算法专用中间对象 ---
@dataclass(slots=True, frozen=True)
class PersonAvailability:
    """给 Domain 算法用的候选对象"""
    person: PersonVO
    availability: AvailabilityVO