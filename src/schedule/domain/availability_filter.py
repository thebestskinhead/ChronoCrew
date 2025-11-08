from __future__ import annotations
from typing import List, Set
from schedule.model import PersonAvailability, Week

class AvailabilityFilter:
    """
    输入：某个教学周 + 所有 Availability
    输出：该周**全部可排**的 person_id 集合
    """
    @staticmethod
    def filter_for_week(
        candidates: List[PersonAvailability],
        week: Week
    ) -> Set[int]:
        ok: set[int] = set()
        for pa in candidates:
            if pa.availability.is_free_at(week):
                ok.add(pa.person.id)
        return ok

    @staticmethod
    def filter_for_weekday_period(
        candidates: List[PersonAvailability],
        week: Week,
        weekday: int,
        period: int
    ) -> Set[int]:
        """
        仅返回在指定 week + weekday + period 三无冲突的 person_id 集合
        """
        ok: Set[int] = set()
        for pa in candidates:
            if (
                pa.availability.weekday == weekday
                and pa.availability.period == period
                and pa.availability.is_free_at(week)
            ):
                ok.add(pa.person.id)
        return ok