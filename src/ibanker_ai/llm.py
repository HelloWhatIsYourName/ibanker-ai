from __future__ import annotations

import json
import ssl
from collections.abc import Callable, Mapping
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ibanker_ai.config import DeepSeekConfig

Transport = Callable[[str, Mapping[str, str], Mapping[str, Any]], Mapping[str, Any]]


class LLMRequestError(RuntimeError):
    pass


class DeepSeekClient:
    def __init__(self, *, config: DeepSeekConfig, transport: Transport | None = None) -> None:
        if not config.api_key:
            raise ValueError("DEEPSEEK_API_KEY is required")
        self.config = config
        self.transport = transport or (
            lambda url, headers, payload: _urllib_transport(
                url,
                headers,
                payload,
                ca_bundle=config.ca_bundle,
            )
        )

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
        try:
            response = self.transport(
                f"{self.config.base_url}/chat/completions",
                headers,
                payload,
            )
        except Exception as exc:
            raise _request_error(exc) from exc
        return str(response["choices"][0]["message"]["content"])


def _urllib_transport(
    url: str,
    headers: Mapping[str, str],
    payload: Mapping[str, Any],
    *,
    ca_bundle: str = "",
) -> Mapping[str, Any]:
    request = Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=dict(headers),
        method="POST",
    )
    context = _ssl_context(ca_bundle)
    with urlopen(request, timeout=60, context=context) as response:  # noqa: S310 - user-configured API endpoint
        return json.loads(response.read().decode("utf-8"))


def _ssl_context(ca_bundle: str = "") -> ssl.SSLContext:
    if ca_bundle:
        return ssl.create_default_context(cafile=ca_bundle)
    try:
        import certifi
    except Exception:
        return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())


def _request_error(exc: Exception) -> LLMRequestError:
    if isinstance(exc, LLMRequestError):
        return exc
    if isinstance(exc, HTTPError):
        return LLMRequestError(f"DeepSeek 请求失败：HTTP {exc.code}。请检查 API key、额度和模型名。")
    if isinstance(exc, URLError):
        reason = str(exc.reason)
    else:
        reason = str(exc)
    if "certificate" in reason.lower() or "ssl" in reason.lower() or "证书" in reason:
        return LLMRequestError(
            "DeepSeek 请求失败：证书验证失败。"
            "优先尝试重新安装 Python 证书，或在 .env 中设置 DEEPSEEK_CA_BUNDLE 指向可信 CA 证书文件。"
        )
    return LLMRequestError(f"DeepSeek 请求失败：{reason}")
