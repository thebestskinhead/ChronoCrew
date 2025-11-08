import logging
from flask import g
from schedule.domain import ScheduleError

logger = logging.getLogger(__name__)

def handle(exc: Exception):
    """业务异常→友好提示；未知异常→日志ID"""
    if isinstance(exc, ScheduleError):
        return {"code": exc.CODE, "msg": str(exc)}, 200
    # 未预期
    request_id = getattr(g, "request_id", "unknown")
    logger.exception("Unhandled error [%s]", request_id)
    return {"code": 500, "msg": f"服务器内部错误，日志ID：{request_id}"}, 200