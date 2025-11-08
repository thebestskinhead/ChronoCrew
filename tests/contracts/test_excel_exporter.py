from schedule.infrastructure.excel import ExcelExporter

def test_generate_5x4():
    exp = ExcelExporter()
    exp.write_header(days=[1, 3, 5])          # 周一、三、五
    exp.write_cell(weekday=1, period=2, names=["Alice", "Bob"])
    exp.write_cell(weekday=3, period=4, names=["Cathy"])
    # 无人的格子不调 write_cell，自动留空
    xlsx_bytes = exp.save()
    assert len(xlsx_bytes) > 2000
    assert xlsx_bytes.startswith(b"PK")       # xlsx 文件头