from io import BytesIO
from typing import List
import xlsxwriter
from schedule.model import Weekday, Period

class XlsxWriter:
    def __init__(self) -> None:
        self.output = BytesIO()
        self.workbook = xlsxwriter.Workbook(self.output)
        self.worksheet = self.workbook.add_worksheet("Schedule")

    def write_header(self, days: List[int]) -> None:
        """第一行写星期标题"""
        headers = ["节次"] + [f"星期{d}" for d in days]
        for col, header in enumerate(headers):
            self.worksheet.write(0, col, header)
            self.worksheet.set_column(col, col, 18)  # 设置列宽

    def write_cell(self, weekday: Weekday, period: Period, names: List[str]) -> None:
        """把 names 填入对应格子"""
        col = weekday + 1   # 第 1 列是“节次”
        row = period + 1    # 第 1 行是表头
        self.worksheet.write(row, 0, f"第{period}节")  # 左侧节次
        self.worksheet.write(row, col, "\n".join(names))
        self.worksheet.set_row(row, 30)  # 设置行高

    def save(self) -> bytes:
        self.workbook.close()
        return self.output.getvalue()