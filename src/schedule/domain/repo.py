# src/schedule/domain/repo/__init__.py
from __future__ import annotations
from typing import Protocol, List, Dict, runtime_checkable
from schedule.model import PersonVO, AvailabilityVO, ShiftCounterVO, ShiftRecordVO

@runtime_checkable
class IPersonRepo(Protocol):
    def list_available(self, week: int, weekday: int, period: int) -> List[PersonVO]: ...
    def get(self, pid: int) -> PersonVO | None: ...

@runtime_checkable
class IAvailabilityRepo(Protocol):
    def list_by_weekday_period(self, weekday: int, period: int) -> List[AvailabilityVO]: ...
    def by_person_week_weekday_period(
        self, person_id: int, week: int, weekday: int, period: int
    ) -> AvailabilityVO | None: ...

@runtime_checkable
class ICounterRepo(Protocol):
    def get_dict(self, pids: List[int]) -> Dict[int, ShiftCounterVO]: ...
    def incr(self, pid: int, delta: int = 1) -> None: ...

@runtime_checkable
class IRecordRepo(Protocol):
    def add_batch(self, records: List[ShiftRecordVO]) -> None: ...

@runtime_checkable
class IExcelExporter(Protocol):
    def write_header(self, days: List[int]) -> None: ...
    def write_cell(self, weekday: int, period: int, names: List[str]) -> None: ...
    def save(self) -> bytes: ...

__all__ = [
    "IPersonRepo",
    "IAvailabilityRepo",
    "ICounterRepo",
    "IRecordRepo",
    "IExcelExporter",
]