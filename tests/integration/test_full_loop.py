"""
验证：对用户选择的 *所有* (weekday,period) 循环排班；
      并检查 Excel 输出包含预期名字。
"""
import random
from pathlib import Path
from openpyxl import load_workbook
from schedule.application import BuildScheduleService
from schedule.application.uow_context import UoWContext
from schedule.infrastructure.db import session_scope
from schedule.infrastructure.db.repositories import (
    PersonRepo, AvailabilityRepo, ShiftCounterRepo, ShiftRecordRepo,
)
from schedule.infrastructure.db.orm import (
    Base, PersonOrm, AvailabilityOrm, ShiftCounterOrm
)
from schedule.infrastructure.excel import ExcelExporter
from schedule.model import BuildRequestDTO

def test_loop_all_selected_cells():
    """前端勾选周一、周三，每格 2 人，共 2×4=8 个格子"""
    req = BuildRequestDTO(week=2, days=[1, 3], need_per_cell=2)

    with session_scope() as s:
        # 创建所有表
        Base.metadata.create_all(s.bind)
        # ---- 造数据 ----
        for i in range(1, 6):
            s.add(PersonOrm(id=i, name=f"P{i}"))
            # 所有人周一 & 周三 全部 4 个时段都空闲
            for wd in [1, 3]:
                for pd in range(1, 5):
                    s.add(AvailabilityOrm(
                        person_id=i, weekday=wd, period=pd,
                        free_weeks=1 << (req.week - 1)      # 第 2 周无课
                    ))
            s.add(ShiftCounterOrm(person_id=i, count=0))
        s.flush()

        # ---- 运行完整用例 ----
        uow = UoWContext(
            person=PersonRepo(s),
            availability=AvailabilityRepo(s),
            counter=ShiftCounterRepo(s),
            record=ShiftRecordRepo(s),
        )
        svc = BuildScheduleService(uow=uow, exporter=ExcelExporter())
        resp = svc.build(req)

        # ---- 验证 Excel ----
        tmp = Path("/tmp/loop_test.xlsx")
        tmp.write_bytes(resp.file_bytes)
        wb = load_workbook(tmp)
        ws = wb.active
        # 表头应为 节次 | 星期一 | 星期三
        assert ws[1][1].value == "节次"
        assert ws[1][2].value == "星期1"
        assert ws[1][3].value == "星期3"
        # 第 2 节第 1 列（周一）应有人名
        cell_val = ws[3][2].value          # row=3 → 第 2 节
        assert cell_val is not None
        names = cell_val.split("\n")
        assert len(names) == 2             # 每格 2 人
        # 计数器也涨了
        counter_rows = s.query(ShiftCounterOrm).all()
        total = sum(r.count for r in counter_rows)
        assert total == 2 * 8              # 2 人 × 8 格