from __future__ import annotations
from typing import List, Dict
from dataclasses import dataclass

# 控制数据库写入的开关，默认为 True（启用写入）
ENABLE_DB_WRITE = True  # preview 不依赖它，confirm 强制写入

from schedule.model import (
    BuildRequestDTO,
    BuildResponseDTO,
    PreviewResponseDTO,
    ConfirmRequestDTO,
    CellDTO,
    PersonVO,
    AvailabilityVO,
    ShiftCounterVO,
    ShiftRecordVO,
    PersonAvailability,
)
from schedule.domain import AvailabilityFilter, ScheduleAllocator
from schedule.application.uow_context import UoWContext
from schedule.domain.repo import IExcelExporter


@dataclass(slots=True)
class BuildScheduleService:
    """应用服务 = 编排 + 事务边界"""
    uow: UoWContext
    exporter: IExcelExporter

    # ------------------------------------------------------------------
    # 预览接口：仅生成 JSON 表格，不写入数据库
    # ------------------------------------------------------------------
    def preview(self, req: BuildRequestDTO) -> PreviewResponseDTO:
        week = req.week
        days = req.days
        need = req.need_per_cell

        with self.uow.begin() as u:
            # 1. 加载可用性与计数器
            avail_vos = []
            for weekday in range(1, 6):
                for period in range(1, 5):
                    avail_vos.extend(u.availability.list_by_weekday_period(weekday, period))
            counter_dict = u.counter.get_dict([av.person_id for av in avail_vos])

            candidates = [
                PersonAvailability(person=PersonVO(id=av.person_id, name=""), availability=av)
                for av in avail_vos
            ]

            # 2. 构建 grid（5×4）
            grid: List[List[CellDTO]] = [[] for _ in range(5)]  # index = weekday - 1

            weekly_counter: Dict[int, int] = {}
            daily_counter: Dict[int, int] = {}

            for weekday in range(1, 6):
                daily_counter = {}
                grid[weekday - 1] = []
                for period in range(1, req.periods_per_day + 1):
                    if weekday not in days:
                        grid[weekday - 1].append(
                            CellDTO(weekday=weekday, period=period, names=[], person_ids=[])
                        )
                        continue

                    ok_pids = AvailabilityFilter.filter_for_weekday_period(
                        candidates, week, weekday, period
                    )
                    persons = [u.person.get(pid) for pid in ok_pids if pid in counter_dict]
                    persons = [p for p in persons if p]

                    # 每周最多两次，每天最多一次
                    filtered_persons = [
                        p
                        for p in persons
                        if weekly_counter.get(p.id, 0) < 2 and daily_counter.get(p.id, 0) < 1
                    ]
                    if not filtered_persons:
                        filtered_persons = [
                            p for p in persons if weekly_counter.get(p.id, 0) < 2
                        ]

                    selected_ids = ScheduleAllocator.allocate(need, filtered_persons, counter_dict)
                    names = [p.name for p in persons if p.id in selected_ids]

                    grid[weekday - 1].append(
                        CellDTO(
                            weekday=weekday,
                            period=period,
                            names=names,
                            person_ids=selected_ids,
                        )
                    )

                    # 更新计数器（内存级，不写入 DB）
                    for pid in selected_ids:
                        weekly_counter[pid] = weekly_counter.get(pid, 0) + 1
                        daily_counter[pid] = 1

            return PreviewResponseDTO(grid=grid)

    # ------------------------------------------------------------------
    # 确认接口：接收前端 JSON → 写入数据库 → 生成 Excel
    # ------------------------------------------------------------------
    def confirm(self, req: ConfirmRequestDTO) -> BuildResponseDTO:
        week = req.week

        with self.uow.begin() as u:
            records = [
                ShiftRecordVO(
                    week=week,
                    weekday=cell.weekday,
                    period=cell.period,
                    person_id=pid,
                )
                for weekday_row in req.grid
                for cell in weekday_row
                for pid in cell.person_ids
            ]

            # 写入事实表 & 更新计数器
            u.record.add_batch(records)
            for pid in {r.person_id for r in records}:
                u.counter.incr(pid)

            # 生成 Excel
            self.exporter.write_header(list(range(1, 6)))
            for weekday_row in req.grid:
                for cell in weekday_row:
                    self.exporter.write_cell(cell.weekday, cell.period, cell.names)

            file_bytes = self.exporter.save()

        return BuildResponseDTO(file_bytes=file_bytes)