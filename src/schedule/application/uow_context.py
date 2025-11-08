from __future__ import annotations
from contextlib import contextmanager
from typing import TYPE_CHECKING, Iterator

if TYPE_CHECKING:
    from schedule.infrastructure.db import (
        PersonRepo, AvailabilityRepo, ShiftCounterRepo, ShiftRecordRepo,
    )

class UoWContext:
    """一次业务用例里需要的所有仓储 + 事务"""
    def __init__(
        self,
        person: PersonRepo,
        availability: AvailabilityRepo,
        counter: ShiftCounterRepo,
        record: ShiftRecordRepo,
    ) -> None:
        self.person = person
        self.availability = availability
        self.counter = counter
        self.record = record

    @contextmanager
    def begin(self) -> Iterator["UoWContext"]:
        # 外层调用者（service）已包在 session_scope 里，这里直接 yield self
        yield self