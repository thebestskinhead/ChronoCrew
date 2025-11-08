from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol

from schedule.model.dto import AvailImportRequestDTO
from schedule.model import AvailabilityVO

# ---------- 协议（仅本次用例需要） ----------
@dataclass
class IAvailabilityImportRepo(Protocol):
    def add_batch(self, vos: list[AvailabilityVO]) -> None: ...
    # 可选：幂等 - 先清空旧数据
   #def delete_by_person(self, person_id: int) -> None: ...

# ---------- 服务 ----------
@dataclass
class AvailabilityImportService:
    repo: IAvailabilityImportRepo

    def import_from_bitmap(self, req: AvailImportRequestDTO) -> None:
        """事务外由调用者包 UoW；这里只做转换 + 批量写"""
        vos = [
            AvailabilityVO(
                person_id=item.person_id,
                weekday=item.weekday,
                period=item.period,
                free_weeks=item.free_weeks,   # 直接复用位图
            )
            for item in req.items
        ]
        # 简单幂等：先删后插（可按业务调整）
        #for pid in {item.person_id for item in req.items}:
        #    self.repo.delete_by_person(pid)
        self.repo.add_batch(vos)