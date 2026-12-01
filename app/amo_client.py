"""Минимальный amoCRM API-клиент. Разрешены только GET-запросы."""
from __future__ import annotations

import httpx


class AmoReadOnlyClient:
    # Явный список коллекций, которые разрешено читать сборщику.
    ALLOWED_COLLECTIONS = {
        "leads",
        "tasks",
        "events",
        "users",
        "leads/pipelines",
        "talks",
    }

    def __init__(self, base_url: str, access_token: str) -> None:
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(45.0),
            headers={"Authorization": f"Bearer {access_token}"},
        )

    async def get(self, endpoint: str, params: dict | None = None) -> dict:
        if not endpoint.startswith("/api/v4/"):
            raise ValueError("Разрешены только endpoints amoCRM API v4")
        response = await self._client.get(
            f"{self.base_url}{endpoint}", params=params
        )
        response.raise_for_status()
        return response.json()

    async def get_collection(
        self,
        collection: str,
        date_from: int | None = None,
        date_to: int | None = None,
        page_size: int = 250,
        max_pages: int = 100,
    ) -> list[dict]:
        """Читает разрешённую коллекцию постранично; не выполняет запись в CRM."""
        if collection not in self.ALLOWED_COLLECTIONS:
            raise ValueError(f"Коллекция не разрешена для чтения: {collection}")
        if not 1 <= page_size <= 250:
            raise ValueError("page_size должен быть от 1 до 250")
        if max_pages < 1:
            raise ValueError("max_pages должен быть положительным")

        params: dict = {"limit": page_size, "page": 1}
        if date_from is not None:
            params["filter[created_at][from]"] = date_from
        if date_to is not None:
            params["filter[created_at][to]"] = date_to

        items: list[dict] = []
        endpoint = f"/api/v4/{collection}"
        for page in range(1, max_pages + 1):
            params["page"] = page
            payload = await self.get(endpoint, params=params)
            embedded = payload.get("_embedded", {})
            batch = embedded.get(collection.split("/")[-1], [])
            if not isinstance(batch, list):
                raise ValueError(f"Неожиданный формат ответа amoCRM: {collection}")
            items.extend(item for item in batch if isinstance(item, dict))
            if len(batch) < page_size or not batch:
                return items
        raise RuntimeError(
            f"Достигнут предел пагинации ({max_pages} страниц) для {collection}; "
            "результат неполный и не должен использоваться как полный отчёт."
        )

    async def close(self) -> None:
        await self._client.aclose()

    # Намеренно отсутствуют POST, PATCH, PUT и DELETE.
