from typing import Dict, List
from sqlalchemy.orm import Session
from schedule.domain.repo import ICounterRepo
from schedule.model import ShiftCounterVO
from ..orm import ShiftCounterOrm

class ShiftCounterRepo(ICounterRepo):
    def __init__(self, session: Session) -> None:
        self._s = session

    def get_dict(self, pids: List[int]) -> Dict[int, ShiftCounterVO]:
        rows = self._s.query(ShiftCounterOrm).filter(ShiftCounterOrm.person_id.in_(pids)).all()
        return {r.person_id: ShiftCounterVO(person_id=r.person_id, count=r.count) for r in rows}

    def incr(self, pid: int, delta: int = 1) -> None:
        counter = self._s.get(ShiftCounterOrm, pid)
        if not counter:
            counter = ShiftCounterOrm(person_id=pid, count=0)
            self._s.add(counter)
        counter.count += delta