from __future__ import annotations
import random
from typing import List, Dict
from schedule.model import PersonVO, ShiftCounterVO

class ScheduleAllocator:
    """
    输入：需要人数、候选 Person 列表、当前计数器
    输出：最终被选中的 person_id 列表（长度 ≤ need）
    策略：
    1. 按 count 升序分组
    2. 同组内随机
    3. 候选不足时全收
    """
    @staticmethod
    def allocate(
        need: int,
        candidates: List[PersonVO],
        counters: Dict[int, ShiftCounterVO]
    ) -> List[int]:
        if need <= 0 or not candidates:
            return []

        # 按 count 升序排序
        candidates_sorted = sorted(
            candidates,
            key=lambda p: counters[p.id].count
        )

        # 贪心选最小 count 的
        picked: list[int] = []
        for p in candidates_sorted:
            picked.append(p.id)
            if len(picked) == need:
                break

        # 同 count 段随机打乱（均衡微调）
        # 先找到最大/最小 count 边界
        min_count = counters[candidates_sorted[0].id].count
        max_count = counters[candidates_sorted[-1].id].count
        if min_count == max_count:          # 所有人次数相同，整体随机
            random.shuffle(picked)
        else:
            # 按 count 分组，每组内随机打乱
            grouped_candidates: Dict[int, List[PersonVO]] = {}
            for candidate in candidates_sorted:
                count = counters[candidate.id].count
                if count not in grouped_candidates:
                    grouped_candidates[count] = []
                grouped_candidates[count].append(candidate)
            
            # 每组内随机打乱
            for count in grouped_candidates:
                random.shuffle(grouped_candidates[count])
            
            # 重新构建排序后的候选列表（保持count升序，但每组内随机）
            randomized_candidates = []
            for count in sorted(grouped_candidates.keys()):
                randomized_candidates.extend(grouped_candidates[count])
            
            # 重新选择
            picked = []
            for p in randomized_candidates:
                picked.append(p.id)
                if len(picked) == need:
                    break

        return picked