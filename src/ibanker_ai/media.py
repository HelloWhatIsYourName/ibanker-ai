from __future__ import annotations

import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path


class MissingDownloaderError(RuntimeError):
    pass


@dataclass(frozen=True)
class DownloadedMedia:
    audio_path: Path
    source_url: str


Runner = Callable[..., subprocess.CompletedProcess[str]]
Which = Callable[[str], str | None]


def download_bilibili_audio(
    url: str,
    *,
    output_dir: Path | str,
    cookies_from_browser: str = "",
    runner: Runner = subprocess.run,
    which: Which = shutil.which,
) -> DownloadedMedia:
    ytdlp = which("yt-dlp")
    if not ytdlp:
        raise MissingDownloaderError("B站音频下载需要 yt-dlp。安装命令：python -m pip install yt-dlp")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    command = [
        ytdlp,
        "--extract-audio",
        "--audio-format",
        "mp3",
        "--paths",
        str(output_path),
        "--output",
        "%(title).200B [%(id)s].%(ext)s",
        "--print",
        "after_move:filepath",
    ]
    if cookies_from_browser:
        command.extend(["--cookies-from-browser", cookies_from_browser])
    command.append(url)
    result = runner(command, capture_output=True, text=True, check=True)
    audio_path = _last_output_path(result.stdout)
    return DownloadedMedia(audio_path=audio_path, source_url=url)


def _last_output_path(stdout: str) -> Path:
    lines = [line.strip() for line in stdout.splitlines() if line.strip()]
    if not lines:
        raise RuntimeError("yt-dlp 未返回音频文件路径")
    return Path(lines[-1])
