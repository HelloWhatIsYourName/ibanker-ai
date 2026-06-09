from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class MissingTranscriptionDependencyError(RuntimeError):
    pass


@dataclass(frozen=True)
class TranscriptionSegment:
    start: float
    end: float
    text: str


@dataclass(frozen=True)
class TranscriptionResult:
    text: str
    segments: list[TranscriptionSegment]


Engine = Callable[..., dict[str, Any]]


def transcribe_audio_file(
    path: Path | str,
    *,
    model: str = "mlx-community/whisper-large-v3-turbo",
    engine: Engine | None = None,
) -> TranscriptionResult:
    audio_path = Path(path)
    if engine is None and not audio_path.exists():
        raise FileNotFoundError(f"音频文件不存在：{audio_path}")
    transcribe = engine or _load_mlx_whisper_engine()
    raw = transcribe(str(audio_path), path_or_hf_repo=model)
    return _parse_transcription(raw)


def _load_mlx_whisper_engine() -> Engine:
    try:
        import mlx_whisper
    except Exception as exc:  # pragma: no cover - exact import error varies
        raise MissingTranscriptionDependencyError(
            "音频转写需要可用的 mlx-whisper/Metal 环境。"
            "安装命令：python -m pip install mlx-whisper；"
            "如果已安装但提示 No Metal device available，请在普通 macOS 终端运行，或改用外部 GPU 转写。"
        ) from exc
    return mlx_whisper.transcribe


def _parse_transcription(raw: dict[str, Any]) -> TranscriptionResult:
    segments = [
        TranscriptionSegment(
            start=float(segment.get("start", 0.0)),
            end=float(segment.get("end", 0.0)),
            text=str(segment.get("text", "")).strip(),
        )
        for segment in raw.get("segments", [])
    ]
    text = str(raw.get("text", "")).strip()
    if not text and segments:
        text = "\n".join(segment.text for segment in segments if segment.text)
    return TranscriptionResult(text=text, segments=segments)
