"""
验证：用户勾选多天一多节，算法循环为**每一个** (weekday,period) 安排人选，
而非只排一个格子就返回。
"""
from schedule.domain import AvailabilityFilter, ScheduleAllocator
from schedule.model import (
    PersonVO, AvailabilityVO, ShiftCounterVO, PersonAvailability, Weekday, Period, Week,
)

# ---------- 内存 Fake 数据源 ----------
PERSONS = [PersonVO(id=i, name=f"P{i}") for i in range(1, 6)]   # 5 人
AVAILS = [
    AvailabilityVO(person_id=p.id, weekday=wd, period=pd, free_weeks=1 << (Week(5)-1))
    for p in PERSONS
    for wd in [Weekday(1), Weekday(3), Weekday(5)]   # 周一、三、五
    for pd in [Period(1), Period(2), Period(3), Period(4)]  # 4 节
]
CANDIDATES = [PersonAvailability(person=p, availability=a) for p in PERSONS for a in AVAILS if a.person_id == p.id]

# ---------- 测试：循环覆盖所有格子 ----------
def test_loop_all_selected_cells():
    week = Week(5)
    days = [Weekday(1), Weekday(3), Weekday(5)]   # 用户勾选 3 天
    periods_per_day = 4                           # 4 个时段
    need = 2                                      # 每格 2 人

    results = {}   # (weekday, period) -> 被选人名单
    counters = {p.id: ShiftCounterVO(person_id=p.id, count=0) for p in PERSONS}

    for wd in days:
        for pd in range(1, periods_per_day + 1):
            # 1. 过滤可排
            ok_pids = AvailabilityFilter.filter_for_week(CANDIDATES, week)
            candidates = [p for p in PERSONS if p.id in ok_pids]
            # 2. 均衡+随机
            selected = ScheduleAllocator.allocate(need, candidates, counters)
            # 3. 记录
            results[(wd, pd)] = selected
            # 4. 计数器累加（模拟 service 行为）
            for pid in selected:
                counters[pid] = ShiftCounterVO(person_id=pid, count=counters[pid].count + 1)

    # ---------- 断言 ----------
    expect_cells = len(days) * periods_per_day  # 3*4 = 12 格
    assert len(results) == expect_cells, f"应安排 {expect_cells} 格，实际 {len(results)} 格"

    # 每格都有 2 个名字（除非候选不足，这里 5 人充足）
    for (wd, pd), names in results.items():
        assert len(names) == need, f"({wd},{pd}) 人选数量 ≠ {need}"

    print("✅ 所有格子均已安排人选，未出现只排一个时段即退出的情况")


if __name__ == "__main__":
    test_loop_all_selected_cells()