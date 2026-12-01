"""Минимальный amoCRM API-клиент с жестким ограничением на GET."""
import httpx


class AmoReadOnlyClient:
    def __init__(self, base_url: str, access_token: str) -> None:
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            timeout=30,
            headers={"Authorization": f"Bearer {access_token}"},
        )

    async def get(self, endpoint: str, params: dict | None = None) -> dict:
        if not endpoint.startswith("/api/v4/"):
            raise ValueError("Разрешены только endpoints amoCRM API v4")
        response = await self._client.get(f"{self.base_url}{endpoint}", params=params)
        response.raise_for_status()
        return response.json()

    async def close(self) -> None:
        await self._client.aclose()

    # Намеренно отсутствуют POST, PATCH, PUT и DELETE.
