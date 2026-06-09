import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ibanker_ai.media import MissingDownloaderError, download_bilibili_audio
from ibanker_ai.transcribe import MissingTranscriptionDependencyError, transcribe_audio_file


class MediaTranscribeTests(unittest.TestCase):
    def test_download_bilibili_audio_builds_ytdlp_command(self) -> None:
        calls = []

        def fake_runner(command, capture_output, text, check):
            calls.append(command)
            return subprocess.CompletedProcess(command, 0, stdout="/tmp/audio.mp3\n", stderr="")

        with tempfile.TemporaryDirectory() as tmpdir:
            media = download_bilibili_audio(
                "https://www.bilibili.com/video/BV123",
                output_dir=Path(tmpdir),
                runner=fake_runner,
                which=lambda name: "/usr/local/bin/yt-dlp",
            )

        self.assertEqual(media.audio_path, Path("/tmp/audio.mp3"))
        self.assertIn("yt-dlp", calls[0][0])
        self.assertIn("https://www.bilibili.com/video/BV123", calls[0])

    def test_download_bilibili_audio_accepts_browser_cookie_source(self) -> None:
        calls = []

        def fake_runner(command, capture_output, text, check):
            calls.append(command)
            return subprocess.CompletedProcess(command, 0, stdout="/tmp/audio.mp3\n", stderr="")

        with tempfile.TemporaryDirectory() as tmpdir:
            download_bilibili_audio(
                "https://www.bilibili.com/video/BV123",
                output_dir=Path(tmpdir),
                cookies_from_browser="safari",
                runner=fake_runner,
                which=lambda name: "/usr/local/bin/yt-dlp",
            )

        self.assertIn("--cookies-from-browser", calls[0])
        self.assertIn("safari", calls[0])

    def test_download_bilibili_audio_reports_missing_ytdlp(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(MissingDownloaderError):
                download_bilibili_audio(
                    "https://www.bilibili.com/video/BV123",
                    output_dir=Path(tmpdir),
                    which=lambda name: None,
                )

    def test_transcribe_audio_file_uses_injected_engine(self) -> None:
        def fake_engine(path, path_or_hf_repo):
            return {
                "text": "机器人订单改善。",
                "segments": [{"start": 0.0, "end": 2.5, "text": "机器人订单改善。"}],
            }

        result = transcribe_audio_file(
            Path("/tmp/audio.mp3"),
            model="mlx-community/whisper-large-v3-turbo",
            engine=fake_engine,
        )

        self.assertEqual(result.text, "机器人订单改善。")
        self.assertEqual(result.segments[0].start, 0.0)
        self.assertEqual(result.segments[0].text, "机器人订单改善。")

    def test_transcribe_audio_file_reports_missing_audio_before_loading_engine(self) -> None:
        with self.assertRaises(FileNotFoundError):
            transcribe_audio_file(Path("/tmp/ibanker-ai-missing-audio.mp3"))

    def test_transcribe_audio_file_reports_missing_mlx_whisper(self) -> None:
        with patch.dict("sys.modules", {"mlx_whisper": None}):
            with self.assertRaises(MissingTranscriptionDependencyError):
                with tempfile.TemporaryDirectory() as tmpdir:
                    path = Path(tmpdir) / "audio.mp3"
                    path.write_bytes(b"fake")
                    transcribe_audio_file(path)


if __name__ == "__main__":
    unittest.main()
