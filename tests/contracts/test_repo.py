from schedule.infrastructure.db import session_scope, engine
from schedule.infrastructure.db.repositories import PersonRepo, AvailabilityRepo
from schedule.model import PersonVO, AvailabilityVO
from schedule.infrastructure.db.orm import PersonOrm, AvailabilityOrm, Base

def test_person_repo():
    Base.metadata.create_all(engine)
    with session_scope() as s:
        repo = PersonRepo(s)
        s.add(PersonOrm(id=1, name="Alice"))
        s.flush()
        vo = repo.get(1)
        assert vo == PersonVO(id=1, name="Alice")