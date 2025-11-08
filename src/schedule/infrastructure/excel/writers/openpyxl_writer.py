from io import BytesIO
from typing import List
import openpyxl
from openpyxl.styles import Alignment, Font
from schedule.model import Weekday, Period

class OpenpyxlWriter:
    def __init__(self) -> None:
        self.wb = openpyxl.Workbook()
        self.ws = self.wb.active
        self.ws.title = "Schedule"

    def write_header(self, days: List[int]) -> None:
        """第一行写星期标题"""
        headers = ["节次"] + [f"星期{d}" for d in days]
        self.ws.append(headers)
        for cell in self.ws[1]:
            cell.font = Font(bold=True)

    def write_cell(self, weekday: Weekday, period: Period, names: List[str]) -> None:
        """把 names 填入对应格子"""
        col = weekday + 1   # 第 1 列是“节次”
        row = period + 1    # 第 1 行是表头
        self.ws.cell(row=row, column=1, value=f"第{period}节")  # 左侧节次
        self.ws.cell(row=row, column=col, value="\n".join(names))
        self.ws.cell(row=row, column=col).alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )

    def save(self) -> bytes:
        buf = BytesIO()
        self.wb.save(buf)
        return buf.getvalue()