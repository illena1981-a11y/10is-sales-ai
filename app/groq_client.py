"""Minimal async client for Groq Chat Completions API."""
from __future__ import annotations

import httpx


class GroqClient:
    def __init__(
        self,
        api_key: str,
        model: str = "llama-3.3-70b-versatile",
        base_url: str = "https://api.groq.com/openai/v1",
    ) -> None:
        if not api_key:
            raise ValueError("GROQ_API_KEY is required")
        self.model = model
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            timeout=httpx.Timeout(180.0),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )

    async def analyze(self, instructions: str, text: str) -> str:
        """Analyze supplied text without enabling conversation state."""
        response = await self._client.post(
            "/chat/completions",
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": text},
                ],
                "temperature": 0.1,
            },
        )
        response.raise_for_status()
        payload = response.json()
        try:
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("Groq API returned an unexpected response") from exc
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Groq API returned empty text")
        return content

    async def close(self) -> None:
        await self._client.aclose()
