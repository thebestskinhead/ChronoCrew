class ScheduleError(Exception):
    """根异常，应用层会 catch 并转 HTTP"""
    pass

class NoCandidateError(ScheduleError):
    """某个格子完全没人可排，留空即可"""
    pass