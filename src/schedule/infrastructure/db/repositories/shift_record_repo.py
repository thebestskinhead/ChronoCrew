from typing import List
from sqlalchemy.orm import Session
from schedule.domain.repo import IRecordRepo
from schedule.model import ShiftRecordVO
from ..orm import ShiftRecordOrm


class ShiftRecordRepo(IRecordRepo):
    def __init__(self, session: Session) -> None:
        self._s = session

    def add_batch(self, records: List[ShiftRecordVO]) -> None:
        self._s.add_all(
            [
                ShiftRecordOrm(
                    week=r.week,
                    weekday=r.weekday,
                    period=r.period,
                    person_id=r.person_id,
                )
                for r in records
            ]
        )
        self._s.commit()
   