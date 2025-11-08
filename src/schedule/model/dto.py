from __future__ import annotations
from dataclasses import dataclass
from typing import List


@dataclass(slots=True)
class BuildRequestDTO:
    week: int
    days: list[int]
    periods_per_day: int = 4
    need_per_cell: int = 2

@dataclass(slots=True)
class BuildResponseDTO:
    file_bytes: bytes        # Excel 二进制
    file_name: str = "schedule_week_{week}.xlsx"

@dataclass(slots=True)
class CellDTO:
    weekday: int
    period: int
    names: List[str]
    person_ids: List[int]

@dataclass(slots=True)
class PreviewResponseDTO:
    grid: List[List[CellDTO]]  # 5×4 表格，外层是 weekday，内层是 period

@dataclass(slots=True)
class ConfirmRequestDTO:
    week: int
    days: List[int]
    grid: List[List[CellDTO]]

@dataclass(slots=True)
class AvailImportItemDTO:
    person_id: int
    weekday  : int          # 1..5
    period   : int          # 1..4
    free_weeks: int         # 已经是一个 30-bit 位图整数

@dataclass(slots=True)
class AvailImportRequestDTO:
    items: List[AvailImportItemDTO]