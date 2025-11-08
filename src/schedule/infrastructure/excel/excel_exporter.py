from __future__ import annotations
from typing import List
from .writers.openpyxl_writer import OpenpyxlWriter   # 默认实现

class ExcelExporter:
    """基础设施层入口，方便以后切换 writer"""
    def __init__(self, writer: IExcelExporter | None = None):
        self._writer = writer or OpenpyxlWriter()

    def write_header(self, days: List[int]) -> None:
        self._writer.write_header(days)

    def write_cell(self, weekday: int, period: int, names: List[str]) -> None:
        self._writer.write_cell(weekday, period, names)

    def save(self) -> bytes:
        return self._writer.save()