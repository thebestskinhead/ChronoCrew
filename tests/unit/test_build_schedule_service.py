#!/usr/bin/env python3
"""
模拟 BuildScheduleService 完整用例的测试脚本
-------------------------------------------
- 0 框架依赖（纯 Python）
- 使用内存 Fake 实现所有 Repository / Exporter
- 验证：对所有勾选时段循环排班 → Excel 字节流 → 计数器 +1
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Protocol
from pathlib import Path
import tempfile

# ---------- model ----------
from schedule.model import (
    BuildRequestDTO, BuildResponseDTO,
    PersonVO, AvailabilityVO, ShiftCounterVO, ShiftRecordVO,
    PersonAvailability, Week, Weekday, Period, Bitmap30
)
from schedule.model.bitmap_tools import set_bmp

# ---------- domain ----------
from schedule.domain import AvailabilityFilter, ScheduleAllocator

# ---------- 内存 Fake ----------
@dataclass
class FakePersonRepo:
    _data: Dict[int, str]                                  # id -> name

    def get(self, pid: int) -> Optional[PersonVO]:
        return PersonVO(id=pid, name=self._data[pid]) if pid in self._data else None

    def list_available(self, week: int, weekday: int, period: int) -> List[PersonVO]:
        # 简化：全部返回
        return [PersonVO(id=pid, name=name) for pid, name in self._data.items()]

@dataclass
class FakeAvailabilityRepo:
    _data: List[AvailabilityVO]                            # 全表

    def list_by_weekday_period(self, weekday: int, period: int) -> List[AvailabilityVO]:
        return [av for av in self._data if av.weekday == weekday and av.period == period]

@dataclass
class FakeCounterRepo:
    _counter: Dict[int, int] = field(default_factory=dict) # id -> count

    def get_dict(self, pids: List[int]) -> Dict[int, ShiftCounterVO]:
        return {pid: ShiftCounterVO(person_id=pid, count=self._counter.get(pid, 0)) for pid in pids}

    def incr(self, pid: int, delta: int = 1) -> None:
        self._counter[pid] = self._counter.get(pid, 0) + delta

@dataclass
class FakeRecordRepo:
    _records: List[ShiftRecordVO] = field(default_factory=list)

    def add_batch(self, records: List[ShiftRecordVO]) -> None:
        self._records.extend(records)

# ---------- 内存 Excel Fake ----------
class FakeExcelExporter:
    def __init__(self) -> None:
        self.headers: List[int] = []
        self.cells: Dict[tuple[int, int], List[str]] = {}   # (weekday,period) -> names

    def write_header(self, days: List[int]) -> None:
        self.headers = days

    def write_cell(self, weekday: Weekday, period: Period, names: List[str]) -> None:
        self.cells[(weekday, period)] = names

    def save(self) -> bytes:
        # 简单文本序列化，方便断言
        lines = ["\t".join(f"星期{d}" for d in self.headers)]
        for pd in range(1, 5):                       # 固定 4 个时段
            row = [f"第{pd}节"]
            for wd in self.headers:
                key = (wd, pd)
                row.append(",".join(self.cells.get(key, [])))
            lines.append("\t".join(row))
        return "\n".join(lines).encode("utf-8")

# ---------- 轻量 UoW ----------
@dataclass
class FakeUoW:
    person: FakePersonRepo
    availability: FakeAvailabilityRepo
    counter: FakeCounterRepo
    record: FakeRecordRepo

# ---------- 模拟的 BuildScheduleService ----------
@dataclass
class MockBuildScheduleService:
    uow: FakeUoW
    exporter: FakeExcelExporter

    def build(self, req: BuildRequestDTO) -> BuildResponseDTO:
        week = req.week
        days = req.days
        need = req.need_per_cell

        # 1. 加载数据
        avail_vos = []
        for wd in days:
            for pd in range(1, req.periods_per_day + 1):
                avail_vos += self.uow.availability.list_by_weekday_period(wd, pd)
        counter_dict = self.uow.counter.get_dict([av.person_id for av in avail_vos])

        # 2. 构造候选
        candidates = [
            PersonAvailability(
                person=self.uow.person.get(av.person_id),
                availability=av
            )
            for av in avail_vos if self.uow.person.get(av.person_id)
        ]

        # 3. 写表头
        self.exporter.write_header(days)

        records: List[ShiftRecordVO] = []
        for wd in days:
            for pd in range(1, req.periods_per_day + 1):
                # 3.1 可排过滤
                ok_pids = AvailabilityFilter.filter_for_week(candidates, week)
                persons = [self.uow.person.get(pid) for pid in ok_pids]
                persons = [p for p in persons if p]

                # 3.2 均衡+随机
                selected_ids = ScheduleAllocator.allocate(need, persons, counter_dict)
                names = [p.name for p in persons if p and p.id in selected_ids]
                self.exporter.write_cell(wd, pd, names)

                # 3.3 记录 & 计数器
                for pid in selected_ids:
                    records.append(ShiftRecordVO(
                        week=week, weekday=wd, period=pd, person_id=pid
                    ))
                    self.uow.counter.incr(pid)

        # 4. 写事实表
        self.uow.record.add_batch(records)

        # 5. 生成文件
        file_bytes = self.exporter.save()
        return BuildResponseDTO(file_bytes=file_bytes)

# ---------- 测试场景 ----------
def test_full_loop():
    # 1. 造 5 个人，周一/周三 全部时段无课
    persons = {i: f"P{i}" for i in range(1, 6)}
    avail_records = []
    week_to_set = 2
    for pid in persons:
        for wd in [1, 3]:                   # 周一、周三
            for pd in range(1, 5):          # 4 个时段
                bmp = set_bmp(0, week_to_set)
                avail_records.append(
                    AvailabilityVO(person_id=pid, weekday=wd, period=pd, free_weeks=Bitmap30(bmp))
                )

    # 2. 组装 Fake
    uow = FakeUoW(
        person=FakePersonRepo(persons),
        availability=FakeAvailabilityRepo(avail_records),
        counter=FakeCounterRepo(),
        record=FakeRecordRepo(),
    )
    exporter = FakeExcelExporter()
    svc = MockBuildScheduleService(uow=uow, exporter=exporter)

    # 3. 调用
    req = BuildRequestDTO(week=week_to_set, days=[1, 3], need_per_cell=2)
    resp = svc.build(req)

    # 4. 断言 Excel 内容
    text = resp.file_bytes.decode()
    print("---- Excel snapshot ----")
    print(text)
    # 周一、周三 各 4 行，每行应出现 2 个名字
    lines = text.splitlines()
    assert "星期1" in lines[0] and "星期3" in lines[0]
    data_rows = [ln for ln in lines[1:] if ln.strip()]
    assert len(data_rows) == 4
    for row in data_rows:
        _, mon, wed = row.split("\t")
        assert len(mon.split(",")) == 2
        assert len(wed.split(",")) == 2

    # 5. 断言计数器
    total = sum(svc.uow.counter._counter.values())
    assert total == 2 * 4 * 2          # 2人 × 4时段 × 2天

    print("✅ 模拟 BuildScheduleService 全链路通过！")

if __name__ == "__main__":
    test_full_loop()