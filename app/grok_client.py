"""Minimal async client for Grok via the xAI Responses API."""
from __future__ import annotations

import httpx


class GrokClient:
    def __init__(
        self,
        api_key: str,
        model: str = "grok-4.7",
        base_url: str = "https://api.x.ai/v1",
    ) -> None:
        if not api_key:
            raise ValueError("XAI_API_KEY is required")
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
        """Send text for analysis; do not retain the response server-side."""
        response = await self._client.post(
            "/responses",
            json={
                "model": self.model,
                "instructions": instructions,
                "input": text,
                "store": False,
            },
        )
        response.raise_for_status()
        payload = response.json()

        output_text = payload.get("output_text")
        if output_text:
            return output_text

        chunks: list[str] = []
        for item in payload.get("output", []):
            if item.get("type") == "message":
                for part in item.get("content", []):
                    if part.get("type") == "output_text" and part.get("text"):
                        chunks.append(part["text"])
        if not chunks:
            raise ValueError("Grok API returned no text output")
        return "\n".join(chunks)

    async def close(self) -> None:
        await self._client.aclose()
