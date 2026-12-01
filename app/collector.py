"""Read-only daily snapshot collection from amoCRM."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from app.amo_client import AmoReadOnlyClient


def day_bounds(report_date: date, timezone: str = "Europe/Moscow") -> tuple[int, int]:
    """Return inclusive Unix timestamps for one Moscow calendar day by default."""
    tz = ZoneInfo(timezone)
    start = datetime.combine(report_date, time.min, tzinfo=tz)
    end = datetime.combine(report_date + timedelta(days=1), time.min, tzinfo=tz)
    return int(start.timestamp()), int(end.timestamp()) - 1


async def collect_daily_snapshot(
    client: AmoReadOnlyClient,
    report_date: date,
    timezone: str = "Europe/Moscow",
) -> dict[str, Any]:
    """Collect raw CRM facts for a day; this function never writes to amoCRM."""
    date_from, date_to = day_bounds(report_date, timezone)

    # These collections are read independently so a permissions/API failure is
    # visible and cannot silently turn into a zero count.
    result: dict[str, Any] = {
        "report_date": report_date.isoformat(),
        "timezone": timezone,
        "period": {"from": date_from, "to": date_to},
        "collections": {},
        "collection_errors": {},
    }
    requests = {
        "leads_created": ("leads", date_from, date_to),
        "tasks_created": ("tasks", date_from, date_to),
        "events_created": ("events", date_from, date_to),
        "talks": ("talks", None, None),
        "users": ("users", None, None),
        "pipelines": ("leads/pipelines", None, None),
    }

    for key, (collection, start, end) in requests.items():
        try:
            if key == "talks":
                # /api/v4/talks supports only talk/contact/entity/status filters,
                # not created_at date filters. Read metadata and filter locally.
                items = await client.get_collection(collection)
                items = [item for item in items if (
                    date_from <= int(item.get("created_at", 0) or 0) <= date_to
                    or date_from <= int(item.get("updated_at", 0) or 0) <= date_to
                )]
            else:
                items = await client.get_collection(
                    collection, date_from=start, date_to=end
                )
            result["collections"][key] = items
        except Exception as exc:
            # Do not log tokens or message bodies. Preserve the error category
            # so the report can mark the relevant metric as unavailable.
            result["collection_errors"][key] = type(exc).__name__

    return result
