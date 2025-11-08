# src/schedule/model/bitmap_tools.py  （零依赖，纯函数）
MAX_WEEK = 30
MAX_BMP = (1 << MAX_WEEK) - 1   # 0x3FFFFFFF

def week_to_bit(week: int) -> int:
    """1-based week -> 0-based bit position"""
    if not 1 <= week <= MAX_WEEK:
        raise ValueError(f"week must be 1..{MAX_WEEK}")
    return 1 << (week - 1)

def set_bmp(bmp: int, week: int) -> int:
    """把指定周设为 1（无课）"""
    return bmp | week_to_bit(week)

def clr_bmp(bmp: int, week: int) -> int:
    """把指定周设为 0（有课）"""
    return bmp & ~week_to_bit(week)

def get_bmp(bmp: int, week: int) -> bool:
    """该周是否无课"""
    return (bmp & week_to_bit(week)) != 0

def mask_from_days(days: list[int]) -> int:
    """根据多选周次列表生成掩码，供 SQL 按位与过滤"""
    m = 0
    for d in days:
        m = set_bmp(m, d)
    return m & MAX_BMP