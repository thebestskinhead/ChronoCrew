"""
全新的 Schedule 控制器
仅暴露预览/确认/请假三个业务接口 + 静态下载
"""
from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from pydantic import parse_obj_as

from schedule.model import BuildRequestDTO, ConfirmRequestDTO
from schedule.interfaces.web.di_container import get_service

bp = Blueprint("schedule", __name__, url_prefix="/api/schedule")

# ------------------------------------------
# 1. 预览接口（不落地 DB）
# ------------------------------------------
@bp.post("/preview")
def preview_schedule():
    try:
        dto = BuildRequestDTO(**request.get_json(force=True))
    except ValidationError as e:
        return jsonify(code=400, msg=e.errors()), 200

    svc = get_service()
    try:
        resp = svc.preview(dto)
    except Exception as exc:
        from .exception_handler import handle
        return handle(exc)

    return jsonify(code=0, msg="ok", data={"grid": resp.grid})

# ------------------------------------------
# 2. 确认接口（落地 DB + 生成 Excel）
# ------------------------------------------
@bp.post("/confirm")
def confirm_schedule():
    try:
        # ✅ 显式解析嵌套 List[List[CellDTO]]
        raw = request.get_json(force=True)
        dto = parse_obj_as(ConfirmRequestDTO, raw)
    except Exception as e:
        return jsonify(code=400, msg=f"参数格式错误: {e}"), 200

    svc = get_service()
    try:
        resp: BuildResponseDTO = svc.confirm(dto)
    except Exception as exc:
        from .exception_handler import handle
        return handle(exc)

    # 保存临时文件并返回下载链接
    from uuid import uuid4
    from flask import current_app
    file_name = f"{uuid4().hex}.xlsx"
    file_path = current_app.config["DOWNLOAD_FOLDER"] / file_name
    file_path.write_bytes(resp.file_bytes)
    url = f"/download/{file_name}"
    return jsonify(code=0, msg="ok", data={"fileUrl": url})

# ------------------------------------------
# 3. 请假/换班接口（Phase-2 预留）
# ------------------------------------------
@bp.post("/leave")
def leave_or_swap():
    """
    请求体示例：
    {
      "personId": 101,
      "week": 7,
      "weekday": 3,
      "period": 2,
      "type": "leave" | "swap",
      "targetPersonId": 104   // swap 时必填
    }
    """
    # 本期仅占位返回成功
    return jsonify(code=0, msg="ok")

# ------------------------------------------
# 4. 静态下载路由（Flask 自动注册）
# ------------------------------------------
# 在 app.py 中已统一注册 /download/<filename>，无需再次声明