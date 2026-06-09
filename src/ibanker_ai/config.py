from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Mapping


@dataclass(frozen=True)
class DeepSeekConfig:
    api_key: str
    model: str = "deepseek-chat"
    base_url: str = "https://api.deepseek.com"
    ca_bundle: str = ""


def load_deepseek_config(
    *,
    env: Mapping[str, str] | None = None,
    env_file: Path | str | None = Path(".env"),
) -> DeepSeekConfig:
    values = _read_env_file(env_file)
    source = os.environ if env is None else env

    api_key = source.get("DEEPSEEK_API_KEY") or values.get("DEEPSEEK_API_KEY", "")
    model = source.get("DEEPSEEK_MODEL") or values.get("DEEPSEEK_MODEL", "deepseek-chat")
    base_url = source.get("DEEPSEEK_BASE_URL") or values.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    ca_bundle = source.get("DEEPSEEK_CA_BUNDLE") or values.get("DEEPSEEK_CA_BUNDLE", "")

    return DeepSeekConfig(api_key=api_key, model=model, base_url=base_url.rstrip("/"), ca_bundle=ca_bundle)


def _read_env_file(env_file: Path | str | None) -> dict[str, str]:
    if env_file is None:
        return {}

    path = Path(env_file)
    if not path.exists():
        return {}

    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values
