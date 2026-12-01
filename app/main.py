import asyncio
import logging
from app.config import settings
from app.amo_client import AmoReadOnlyClient


async def main() -> None:
    logging.basicConfig(level=settings.log_level)
    if not settings.amo_access_token:
        logging.warning("AMO_ACCESS_TOKEN не задан. Сервис пока не подключается к amoCRM.")
        return
    client = AmoReadOnlyClient(settings.amo_base_url, settings.amo_access_token)
    try:
        await client.get("/api/v4/account")
        logging.info("Подключение к amoCRM подтверждено (read-only).")
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
