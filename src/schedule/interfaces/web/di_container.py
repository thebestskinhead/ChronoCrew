from functools import lru_cache
from pathlib import Path
from schedule.application import BuildScheduleService
from schedule.infrastructure.db import session_scope
from schedule.infrastructure.db.repositories import (
    PersonRepo, AvailabilityRepo, ShiftCounterRepo, ShiftRecordRepo,
)
from schedule.infrastructure.excel import ExcelExporter

DOWNLOAD_FOLDER = Path("tmp").resolve()
DOWNLOAD_FOLDER.mkdir(exist_ok=True)

@lru_cache(maxsize=1)
def get_service() -> BuildScheduleService:
    # 用工厂函数包裹，方便单测 mock
    return BuildScheduleService(
        uow=UoWFactory(),
        exporter=ExcelExporter(),
    )

def UoWFactory():
    from schedule.application.uow_context import UoWContext
    s = session_scope().__enter__()          # 由 Flask 请求生命周期管理
    return UoWContext(
        person=PersonRepo(s),
        availability=AvailabilityRepo(s),
        counter=ShiftCounterRepo(s),
        record=ShiftRecordRepo(s),
    )