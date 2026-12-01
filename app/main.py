import asyncio
import logging

from app.config import settings
from app.amo_client import AmoReadOnlyClient
from app.amo_oauth import AmoOAuth


async def main() -> None:
    logging.basicConfig(level=settings.log_level)
    if settings.amo_client_id and settings.amo_client_secret and settings.amo_redirect_uri:
        oauth = AmoOAuth(
            base_url=settings.amo_base_url,
            client_id=settings.amo_client_id,
            client_secret=settings.amo_client_secret,
            redirect_uri=settings.amo_redirect_uri,
            authorization_code=settings.amo_authorization_code,
            token_file=settings.amo_token_file,
        )
        token = await oauth.access_token()
    elif settings.amo_access_token:
        logging.warning("Используется ручной AMO_ACCESS_TOKEN; для постоянной работы настройте OAuth.")
        token = settings.amo_access_token
    else:
        logging.warning("OAuth amoCRM не настроен. Сервис ожидает секреты окружения.")
        return

    client = AmoReadOnlyClient(settings.amo_base_url, token)
    try:
        account = await client.get("/api/v4/account")
        logging.info("Подключение к amoCRM подтверждено (read-only). Account response received.")
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
