# cli_import_avail.py  (修正后)
import json
from schedule.model.dto import AvailImportRequestDTO, AvailImportItemDTO
from schedule.infrastructure.db import session_scope
from schedule.infrastructure.db.repositories import AvailabilityRepo
from schedule.application.availability_import_service import AvailabilityImportService

sample_json = """
{
  "items": [
    {"person_id": 1, "weekday": 1, "period": 1, "free_weeks": 16385},
    {"person_id": 1, "weekday": 1, "period": 2, "free_weeks": 16385}
  ]
}
"""

def main():
    # 1. 先转 dict，再手动构造 DTO（避免 **dict 错位）
    raw = json.loads(sample_json)
    dto = AvailImportRequestDTO(
        items=[AvailImportItemDTO(**item) for item in raw["items"]]
    )

    # 2. 执行业务
    with session_scope() as s:
        repo = AvailabilityRepo(s)
        svc = AvailabilityImportService(repo)
        svc.import_from_bitmap(dto)
        s.commit()
    print("✅ 位图导入完成")

if __name__ == "__main__":
    main()