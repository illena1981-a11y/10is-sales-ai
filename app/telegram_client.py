import logging

import httpx


logger = logging.getLogger(__name__)


class TelegramClient:
    """Minimal Telegram Bot API client for sending private reports."""

    def __init__(self, bot_token: str, chat_id: str, timeout: float = 20.0) -> None:
        if not bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN is not configured")
        if not chat_id:
            raise ValueError("TELEGRAM_CHAT_ID is not configured")
        self.chat_id = str(chat_id)
        self._client = httpx.AsyncClient(
            base_url=f"https://api.telegram.org/bot{bot_token}/",
            timeout=timeout,
        )

    async def send_message(self, text: str) -> None:
        remaining = text.strip() or 'Отчет пока не содержит данных.'
        while remaining:
            part = remaining[:4096]
            if len(remaining) > 4096:
                split_at = part.rfind("\\n")
                if split_at > 0:
                    part = part[:split_at]
            response = await self._client.post(
                "sendMessage",
                json={"chat_id": self.chat_id, "text": part},
            )
            response.raise_for_status()
            payload = response.json()
            if not payload.get("ok"):
                raise RuntimeError("Telegram API rejected sendMessage")
            remaining = remaining[len(part):].lstrip()

    async def close(self) -> None:
        await self._client.aclose()
