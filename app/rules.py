from datetime import date, datetime, time
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Omsk")
WORK_START = time(9, 0)
WORK_END = time(22, 0)
EXCLUDED_FROM_2026_12_01 = {"Надежда Новак"}


def is_within_working_hours(value: datetime) -> bool:
    local = value.astimezone(TZ)
    return WORK_START <= local.time().replace(tzinfo=None) < WORK_END


def manager_is_active(name: str, report_date: date) -> bool:
    if name in EXCLUDED_FROM_2026_12_01 and report_date >= date(2026, 12, 1):
        return False
    return True
