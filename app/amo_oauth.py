"""OAuth2 token manager for amoCRM with ephemeral-runner secret bootstrap."""
import asyncio
import json
import os
import tempfile
import time
from pathlib import Path

import httpx


class AmoOAuth:
    def __init__(self, base_url: str, client_id: str, client_secret: str,
                 redirect_uri: str, authorization_code: str = "",
                 token_file: str = "data/amo_tokens.json",
                 token_bundle: str = "") -> None:
        self.base_url = base_url.rstrip("/")
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.authorization_code = authorization_code
        self.token_bundle = token_bundle
        self.token_file = Path(token_file)
        self._lock = asyncio.Lock()

    def _read(self) -> dict:
        try:
            return json.loads(self.token_file.read_text(encoding="utf-8"))
        except FileNotFoundError:
            if self.token_bundle:
                try:
                    value = json.loads(self.token_bundle)
                    if isinstance(value, dict):
                        return value
                except (TypeError, json.JSONDecodeError):
                    raise RuntimeError("AMO_TOKEN_BUNDLE is not valid JSON")
            return {}

    def _save(self, data: dict) -> None:
        self.token_file.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(self.token_file.parent), prefix=".amo-token-")
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(data, stream)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp, self.token_file)
            os.chmod(self.token_file, 0o600)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)

    async def access_token(self) -> str:
        async with self._lock:
            data = self._read()
            if data.get("access_token") and data.get("expires_at", 0) > time.time() + 120:
                return data["access_token"]
            if data.get("refresh_token"):
                payload = {
                    "client_id": self.client_id, "client_secret": self.client_secret,
                    "grant_type": "refresh_token", "refresh_token": data["refresh_token"],
                    "redirect_uri": self.redirect_uri,
                }
            elif self.authorization_code:
                payload = {
                    "client_id": self.client_id, "client_secret": self.client_secret,
                    "grant_type": "authorization_code", "code": self.authorization_code,
                    "redirect_uri": self.redirect_uri,
                }
            else:
                raise RuntimeError("Нет OAuth-токенов. Нужен первоначальный authorization code.")
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(f"{self.base_url}/oauth2/access_token", json=payload)
                response.raise_for_status()
                tokens = response.json()
            tokens["expires_at"] = time.time() + int(tokens["expires_in"])
            self._save(tokens)
            self.authorization_code = ""
            return tokens["access_token"]

    def export_bundle(self) -> str:
        if not self.token_file.exists():
            return ""
        return json.dumps(self._read(), separators=(",", ":"))
