
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
from app.config.env import AppConfig


LOCAL_TZ = ZoneInfo(AppConfig.timezone)
UTC_TZ = ZoneInfo("UTC")

def now_local(delay=None) -> datetime:
    """获取当前的本地时间"""
    now = datetime.now(LOCAL_TZ)

    if delay is None:
        return now

    return now + timedelta(seconds=delay)


def now_in_utc(delay=None) -> datetime:
    """获取当前的 UTC 时间"""
    now = datetime.now(UTC_TZ)

    if delay is None:
        return now

    return now + timedelta(seconds=delay)