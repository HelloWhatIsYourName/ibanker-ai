from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from typing import Any
from urllib.request import Request, urlopen

from ibanker_ai.config import DeepSeekConfig

Transport = Callable[[str, Mapping[str, str], Mapping[str, Any]], Mapping[str, Any]]


class DeepSeekClient:
    def __init__(self, *, config: DeepSeekConfig, transport: Transport | None = None) -> None:
        if not config.api_key:
            raise ValueError("DEEPSEEK_API_KEY is required")
        self.config = config
        self.transport = transport or _urllib_transport

    def complete(self, prompt: str, *, system_prompt: str = "") -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        response = self.transport(
            f"{self.config.base_url}/chat/completions",
            headers,
            payload,
        )
        return str(response["choices"][0]["message"]["content"])


def _urllib_transport(url: str, headers: Mapping[str, str], payload: Mapping[str, Any]) -> Mapping[str, Any]:
    request = Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=dict(headers),
        method="POST",
    )
    with urlopen(request, timeout=60) as response:  # noqa: S310 - user-configured API endpoint
        return json.loads(response.read().decode("utf-8"))
