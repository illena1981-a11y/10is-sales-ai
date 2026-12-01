"""Сбор минимального набора данных amoCRM для ежедневного аудита."""
from __future__ import annotations

from app.amo_client import AmoReadOnlyClient


async def collect_daily_window(
    client: AmoReadOnlyClient,
    date_from: int,
    date_to: int,
) -> dict[str, list[dict]]:
    """Собирает данные за интервал Unix time. Только чтение, без изменений CRM."""
    if date_from > date_to:
        raise ValueError("date_from не может быть позже date_to")

    # Запросы выполняются последовательно, чтобы не создавать лишнюю нагрузку на amoCRM.
    return {
        "leads": await client.get_collection("leads", date_from, date_to),
        "tasks": await client.get_collection("tasks", date_from, date_to),
        "events": await client.get_collection("events", date_from, date_to),
        "users": await client.get_collection("users"),
        "pipelines": await client.get_collection("leads/pipelines"),
    }
