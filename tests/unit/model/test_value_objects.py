import pytest
from schedule.model import PersonVO, AvailabilityVO, Bitmap30

def test_bitmap30_field():
    av = AvailabilityVO(
        person_id=Bitmap30(1001),
        weekday=1,
        period=2,
        free_weeks=Bitmap30(0b101)   # 第 1、3 周无课
    )
    assert av.free_weeks == 5