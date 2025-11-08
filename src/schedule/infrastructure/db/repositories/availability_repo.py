# repositories/availability_repo.py
from typing import List
from sqlalchemy.orm import Session
from schedule.domain.repo import IAvailabilityRepo
from schedule.model import AvailabilityVO
from ..orm import AvailabilityOrm

class AvailabilityRepo(IAvailabilityRepo):
    def __init__(self, session: Session) -> None:
        self._s = session

    def by_person_week_weekday_period(
        self, person_id: int, week: int, weekday: int, period: int
    ) -> AvailabilityVO | None:
        row = self._s.query(AvailabilityOrm).get((person_id, weekday, period))
        if not row:
            return None
        return AvailabilityVO(
            person_id=row.person_id,
            weekday=row.weekday,
            period=row.period,
            free_weeks=row.free_weeks,
        )

    def list_by_weekday_period(self, weekday: int, period: int) -> List[AvailabilityVO]:
        rows = self._s.query(AvailabilityOrm).filter_by(weekday=weekday, period=period).all()
        return [
            AvailabilityVO(
                person_id=r.person_id,
                weekday=r.weekday,
                period=r.period,
                free_weeks=r.free_weeks,
            )
            for r in rows
        ]

    def add_batch(self, vos: List[AvailabilityVO]) -> None:
        """Add a batch of availability records"""
        for vo in vos:
            self._s.add(
                AvailabilityOrm(
                    person_id=vo.person_id,
                    weekday=vo.weekday,
                    period=vo.period,
                    free_weeks=vo.free_weeks,
                )
            )