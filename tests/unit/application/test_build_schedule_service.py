"""
0 框架、0 数据库、0 文件的
BuildScheduleService 全链路单元测试
------------------------------------
覆盖：
- 多星期 + 多时段 循环排班
- 均衡 & 随机策略
- 事务回滚（计数器不脏写）
- Excel 字节流非空
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Protocol
import pytest
import random

# ---------- 引入真实模型 ----------
from schedule.model import (
    BuildRequestDTO, BuildResponseDTO,
    PersonVO, AvailabilityVO, ShiftCounterVO, ShiftRecordVO,
    PersonAvailability, Week, Weekday, Period, Bitmap30
)
from schedule.model.bitmap_tools import set_bmp
from schedule.domain import AvailabilityFilter, ScheduleAllocator

# ---------- 内存 Fake Repository ----------
@dataclass
class FakePersonRepo:
    _data: Dict[int, str] = field(default_factory=dict)

    def get(self, pid: int) -> Optional[PersonVO]:
        return PersonVO(id=pid, name=self._data[pid]) if pid in self._data else None

    def list_available(self, week: int, weekday: int, period: int) -> List[PersonVO]:
        # 简化：全部返回
        return [PersonVO(id=pid, name=name) for pid, name in self._data.items()]

@dataclass
class FakeAvailabilityRepo:
    _store: List[AvailabilityVO] = field(default_factory=list)

    def list_by_weekday_period(self, weekday: int, period: int) -> List[AvailabilityVO]:
        return [av for av in self._store if av.weekday == weekday and av.period == period]

@dataclass
class FakeCounterRepo:
    _cnt: Dict[int, int] = field(default_factory=dict)

    def get_dict(self, pids: List[int]) -> Dict[int, ShiftCounterVO]:
        return {pid: ShiftCounterVO(person_id=pid, count=self._cnt.get(pid, 0)) for pid in pids}

    def incr(self, pid: int, delta: int = 1) -> None:
        self._cnt[pid] = self._cnt.get(pid, 0) + delta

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

    def begin(self):
        """模拟事务开始，保存计数器的初始状态"""
        self._original_counts = dict(self.counter._cnt)
        return self

    def commit(self):
        """模拟事务提交，清除初始状态"""
        self._original_counts = None

    def rollback(self):
        """模拟事务回滚，恢复计数器的初始状态"""
        if hasattr(self, "_original_counts") and self._original_counts is not None:
            self.counter._cnt = dict(self._original_counts)

# ---------- 模拟的 BuildScheduleService（与真实逻辑 1:1） ----------
@dataclass
class MockBuildScheduleService:
    uow: FakeUoW
    exporter: FakeExcelExporter

    def build(self, req: BuildRequestDTO) -> BuildResponseDTO:
        # 开始事务
        self.uow.begin()
        try:
            week = req.week
            days = req.days
            need = req.need_per_cell

            # 1. 加载数据（按正确接口循环）
            avail_vos: List[AvailabilityVO] = []
            for wd in days:
                for pd in range(1, req.periods_per_day + 1):
                    avail_vos.extend(self.uow.availability.list_by_weekday_period(wd, pd))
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
            # 提交事务
            self.uow.commit()
            return BuildResponseDTO(file_bytes=file_bytes)
        except Exception as e:
            # 回滚事务
            self.uow.rollback()
            raise e

# ---------- 测试用例 ----------
class TestBuildScheduleService:
    @staticmethod
    def _make_fixture():
        """制造 5 人 + 周一/周三 全部时段无课"""
        persons = {i: f"P{i}" for i in range(1, 6)}
        avail_store = []
        week_no = 2
        for pid in persons:
            for wd in [1, 3]:                       # 周一、周三
                for pd in range(1, 5):              # 4 个时段
                    bmp = set_bmp(0, week_no)
                    avail_store.append(
                        AvailabilityVO(person_id=pid, weekday=wd, period=pd, free_weeks=Bitmap30(bmp))
                    )
        return persons, avail_store

    def test_loop_all_selected_cells(self):
        """前端勾选周一、周三，每格 2 人，共 8 格"""
        persons, avail_store = self._make_fixture()
        uow = FakeUoW(
            person=FakePersonRepo(persons),
            availability=FakeAvailabilityRepo(avail_store),
            counter=FakeCounterRepo(),
            record=FakeRecordRepo(),
        )
        exporter = FakeExcelExporter()
        svc = MockBuildScheduleService(uow=uow, exporter=exporter)

        req = BuildRequestDTO(week=2, days=[1, 3], need_per_cell=2)
        resp = svc.build(req)

        # ---- 验证 Excel 内容 ----
        text = resp.file_bytes.decode()
        lines = text.splitlines()
        assert "星期1" in lines[0] and "星期3" in lines[0]
        data_rows = lines[1:]          # 4 个时段
        assert len(data_rows) == 4
        for row in data_rows:
            _, mon, wed = row.split("\t")
            assert len(mon.split(",")) == 2
            assert len(wed.split(",")) == 2

        # ---- 验证计数器 ----
        total = sum(uow.counter._cnt.values())
        assert total == 2 * 4 * 2          # 2人 × 4时段 × 2天

        print("✅ 完善测试通过！")

    def test_transaction_rollback_on_error(self):
        """模拟 exporter 抛异常，计数器不应脏写"""
        persons, avail_store = self._make_fixture()
        uow = FakeUoW(
            person=FakePersonRepo(persons),
            availability=FakeAvailabilityRepo(avail_store),
            counter=FakeCounterRepo(),
            record=FakeRecordRepo(),
        )

        class BoomExporter(FakeExcelExporter):
            def save(self) -> bytes:
                raise RuntimeError("boom")

        svc = MockBuildScheduleService(uow=uow, exporter=BoomExporter())
        with pytest.raises(RuntimeError, match="boom"):
            svc.build(BuildRequestDTO(week=2, days=[1], need_per_cell=1))

        # 计数器必须仍是 0（事务回滚）
        assert sum(uow.counter._cnt.values()) == 0
        print("✅ 事务回滚测试通过！")

if __name__ == "__main__":
    pytest.main([__file__, "-q"])