"""One-shot daily auditor entry point for GitHub Actions."""
import argparse
import asyncio
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.amo_client import AmoReadOnlyClient
from app.amo_oauth import AmoOAuth
from app.collector import collect_daily_snapshot
from app.config import settings
from app.telegram_client import TelegramClient


def build_factual_report(snapshot: dict, users: list[dict]) -> str:
    report_date = snapshot["report_date"]
    collections = snapshot.get("collections", {})
    errors = snapshot.get("collection_errors", {})
    user_names = {u.get("id"): u.get("name", f"Пользователь {u.get('id')}") for u in users}
    leads = collections.get("leads_created", [])
    tasks = collections.get("tasks_created", [])
    events = collections.get("events_created", [])
    talks = collections.get("talks", [])

    per_manager: dict[int | str, dict] = {}
    for lead in leads:
        uid = lead.get("responsible_user_id", "unknown")
        per_manager.setdefault(uid, {"leads": 0, "tasks": 0, "events": 0})
        per_manager[uid]["leads"] += 1
    for task in tasks:
        uid = task.get("responsible_user_id", "unknown")
        per_manager.setdefault(uid, {"leads": 0, "tasks": 0, "events": 0})
        per_manager[uid]["tasks"] += 1
    for event in events:
        uid = event.get("created_by", "unknown")
        per_manager.setdefault(uid, {"leads": 0, "tasks": 0, "events": 0})
        per_manager[uid]["events"] += 1

    lines = [
        f"10is — ежедневная сводка за {report_date}", "",
        "Данные amoCRM (только чтение):",
        f"Новые сделки: {len(leads) if 'leads_created' in collections else 'нет данных'}",
        f"Создано задач: {len(tasks) if 'tasks_created' in collections else 'нет данных'}",
        f"События CRM: {len(events) if 'events_created' in collections else 'нет данных'}",
        f"Метаданные чатов: {len(talks) if 'talks' in collections else 'нет данных'}", "",
        "По ответственным:",
    ]
    if per_manager:
        for uid, stats in sorted(per_manager.items(), key=lambda item: str(item[0])):
            lines.append(
                f"• {user_names.get(uid, 'Ответственный ' + str(uid))}: "
                f"сделки {stats['leads']}, задачи созданы {stats['tasks']}, "
                f"события {stats['events']}"
            )
    else:
        lines.append("Нет доступных данных для распределения по менеджерам.")
    if errors:
        lines.extend(["", "Не удалось получить:", *[f"• {key}: {value}" for key, value in errors.items()]])
    lines.extend([
        "", "Пока не оцениваются: качество переписки, скорость первого ответа, фактические посещения, оплаты, конверсии и итоговый балл.",
        "Причина: ещё не подтверждён доступ к полным текстам чатов и не проверена связка CRM-событий с оплатами/посещениями. Отсутствующие данные не считаются нулём.",
        "", "Это техническая первая сводка, не KPI-оценка менеджеров.",
    ])
    return "\n".join(lines)


async def run_daily_report() -> None:
    logging.basicConfig(level=settings.log_level)
    required = {
        "TELEGRAM_BOT_TOKEN": settings.telegram_bot_token,
        "TELEGRAM_CHAT_ID": settings.telegram_chat_id,
        "GROQ_API_KEY": settings.groq_api_key,
        "AMO_CLIENT_ID": settings.amo_client_id,
        "AMO_CLIENT_SECRET": settings.amo_client_secret,
        "AMO_REDIRECT_URI": settings.amo_redirect_uri,
    }
    missing = [key for key, value in required.items() if not value]
    if missing:
        raise RuntimeError("Не настроены обязательные секреты: " + ", ".join(missing))

    oauth = AmoOAuth(
        base_url=settings.amo_base_url, client_id=settings.amo_client_id,
        client_secret=settings.amo_client_secret, redirect_uri=settings.amo_redirect_uri,
        authorization_code=settings.amo_authorization_code,
        token_file=settings.amo_token_file, token_bundle=settings.amo_token_bundle,
    )
    token = await oauth.access_token()
    client = AmoReadOnlyClient(settings.amo_base_url, token)
    telegram = TelegramClient(settings.telegram_bot_token, settings.telegram_chat_id)
    try:
        report_date = datetime.now(ZoneInfo(settings.timezone)).date() - timedelta(days=1)
        snapshot = await collect_daily_snapshot(client, report_date, settings.timezone)
        users = snapshot.get("collections", {}).get("users", [])
        await telegram.send_message(build_factual_report(snapshot, users))
        logging.info("Daily factual report sent to Telegram.")
    finally:
        await client.close()
        await telegram.close()


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--daily-report", action="store_true")
    args = parser.parse_args()
    if args.daily_report:
        await run_daily_report()
    else:
        logging.info("Use --daily-report to run one scheduled read-only report.")


if __name__ == "__main__":
    asyncio.run(main())
