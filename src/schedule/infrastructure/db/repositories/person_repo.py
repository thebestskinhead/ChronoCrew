from typing import List
from sqlalchemy.orm import Session
from schedule.domain.repo import IPersonRepo          # 领域协议
from schedule.model import PersonVO
from ..orm import PersonOrm

class PersonRepo(IPersonRepo):
    def __init__(self, session: Session) -> None:
        self._s = session

    def get(self, pid: int) -> PersonVO | None:
        po = self._s.get(PersonOrm, pid)
        return PersonVO(id=po.id, name=po.name) if po else None

    def list_available(self, week: int, weekday: int, period: int) -> List[PersonVO]:
        """某周某时段确实无课的人"""
        from ..orm import AvailabilityOrm
        rows = (
            self._s.query(PersonOrm)
            .join(AvailabilityOrm)
            .filter(
                AvailabilityOrm.weekday == weekday,
                AvailabilityOrm.period == period,
                # 按位与 ≠ 0 表示该周无课
                (AvailabilityOrm.free_weeks.op('&')(1 << (week - 1))) != 0
            )
            .all()
        )
        return [PersonVO(id=r.id, name=r.name) for r in rows]