import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import Mock, patch

from ibanker_ai.media import DownloadedMedia
from ibanker_ai.transcribe import TranscriptionResult, TranscriptionSegment
from ibanker_ai.cli import build_parser, run
from ibanker_ai.llm import LLMRequestError
from ibanker_ai.web import render_home


class CliWebTests(unittest.TestCase):
    def test_cli_parser_includes_core_commands(self) -> None:
        parser = build_parser()
        help_text = parser.format_help()

        self.assertIn("ingest", help_text)
        self.assertIn("ask", help_text)
        self.assertIn("digest", help_text)
        self.assertIn("web", help_text)
        self.assertIn("llm", help_text)

    def test_cli_ingest_text_then_ask(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir) / "data"
            text_path = Path(tmpdir) / "note.txt"
            text_path.write_text("机器人订单改善。", encoding="utf-8")

            with redirect_stdout(StringIO()):
                ingest_code = run(["--data-dir", str(data_dir), "ingest", "text", str(text_path)])
                ask_code = run(["--data-dir", str(data_dir), "ask", "机器人"])

            self.assertEqual(ingest_code, 0)
            self.assertEqual(ask_code, 0)

    def test_cli_ingest_audio_transcribes_and_stores_document(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir) / "data"
            audio_path = Path(tmpdir) / "audio.mp3"
            audio_path.write_bytes(b"fake audio")
            transcript = TranscriptionResult(
                text="机器人订单改善。",
                segments=[TranscriptionSegment(start=0, end=2, text="机器人订单改善。")],
            )

            with (
                patch("ibanker_ai.cli.transcribe_audio_file", return_value=transcript),
                redirect_stdout(StringIO()),
            ):
                ingest_code = run(["--data-dir", str(data_dir), "ingest", "audio", str(audio_path)])
                ask_code = run(["--data-dir", str(data_dir), "ask", "机器人"])

            self.assertEqual(ingest_code, 0)
            self.assertEqual(ask_code, 0)

    def test_cli_ingest_audio_missing_file_returns_error_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir) / "data"

            with redirect_stdout(StringIO()) as output:
                code = run(["--data-dir", str(data_dir), "ingest", "audio", str(Path(tmpdir) / "missing.mp3")])

            self.assertEqual(code, 2)
            self.assertIn("音频文件不存在", output.getvalue())

    def test_cli_ingest_bilibili_downloads_transcribes_and_stores_document(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir) / "data"
            transcript = TranscriptionResult(
                text="半导体库存风险需要警惕。",
                segments=[TranscriptionSegment(start=0, end=3, text="半导体库存风险需要警惕。")],
            )

            with (
                patch(
                    "ibanker_ai.cli.download_bilibili_audio",
                    return_value=DownloadedMedia(Path(tmpdir) / "audio.mp3", "https://www.bilibili.com/video/BV123"),
                ) as downloader,
                patch("ibanker_ai.cli.transcribe_audio_file", return_value=transcript),
                redirect_stdout(StringIO()),
            ):
                ingest_code = run(
                    [
                        "--data-dir",
                        str(data_dir),
                        "ingest",
                        "bilibili",
                        "https://www.bilibili.com/video/BV123",
                    ]
                )
                ask_code = run(["--data-dir", str(data_dir), "ask", "半导体"])

            self.assertEqual(ingest_code, 0)
            self.assertEqual(ask_code, 0)
            downloader.assert_called_once()

    def test_cli_ingest_bilibili_passes_browser_cookie_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir) / "data"
            transcript = TranscriptionResult(text="恒生科技走势。", segments=[])

            with (
                patch(
                    "ibanker_ai.cli.download_bilibili_audio",
                    return_value=DownloadedMedia(Path(tmpdir) / "audio.mp3", "https://www.bilibili.com/video/BV123"),
                ) as downloader,
                patch("ibanker_ai.cli.transcribe_audio_file", return_value=transcript),
                redirect_stdout(StringIO()),
            ):
                code = run(
                    [
                        "--data-dir",
                        str(data_dir),
                        "ingest",
                        "bilibili",
                        "--cookies-from-browser",
                        "safari",
                        "https://www.bilibili.com/video/BV123",
                    ]
                )

            self.assertEqual(code, 0)
            self.assertEqual(downloader.call_args.kwargs["cookies_from_browser"], "safari")

    def test_cli_llm_command_uses_deepseek_client(self) -> None:
        fake_client = Mock()
        fake_client.complete.return_value = "DeepSeek 回答"

        with (
            patch("ibanker_ai.cli.load_deepseek_config", return_value=Mock(api_key="key")),
            patch("ibanker_ai.cli.DeepSeekClient", return_value=fake_client),
            redirect_stdout(StringIO()) as output,
        ):
            code = run(["llm", "总结机器人机会"])

        self.assertEqual(code, 0)
        self.assertIn("DeepSeek 回答", output.getvalue())
        fake_client.complete.assert_called_once()

    def test_cli_llm_command_reports_request_error_without_traceback(self) -> None:
        fake_client = Mock()
        fake_client.complete.side_effect = LLMRequestError("DeepSeek 请求失败：证书验证失败。")

        with (
            patch("ibanker_ai.cli.load_deepseek_config", return_value=Mock(api_key="key")),
            patch("ibanker_ai.cli.DeepSeekClient", return_value=fake_client),
            redirect_stdout(StringIO()) as output,
        ):
            code = run(["llm", "测试"])

        self.assertEqual(code, 2)
        self.assertIn("DeepSeek 请求失败", output.getvalue())

    def test_cli_ask_with_llm_uses_local_context_and_deepseek(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir) / "data"
            text_path = Path(tmpdir) / "note.txt"
            text_path.write_text("机器人订单改善。", encoding="utf-8")
            fake_client = Mock()
            fake_client.complete.return_value = "DeepSeek 基于本地材料回答"

            with redirect_stdout(StringIO()):
                run(["--data-dir", str(data_dir), "ingest", "text", str(text_path)])

            with (
                patch("ibanker_ai.cli.load_deepseek_config", return_value=Mock(api_key="key")),
                patch("ibanker_ai.cli.DeepSeekClient", return_value=fake_client),
                redirect_stdout(StringIO()) as output,
            ):
                code = run(["--data-dir", str(data_dir), "ask", "--llm", "机器人"])

            self.assertEqual(code, 0)
            self.assertIn("DeepSeek 基于本地材料回答", output.getvalue())
            fake_client.complete.assert_called_once()

    def test_cli_ask_with_llm_reports_request_error_without_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_dir = Path(tmpdir) / "data"
            text_path = Path(tmpdir) / "note.txt"
            text_path.write_text("机器人订单改善。", encoding="utf-8")
            fake_client = Mock()
            fake_client.complete.side_effect = LLMRequestError("DeepSeek 请求失败：网络不可用。")

            with redirect_stdout(StringIO()):
                run(["--data-dir", str(data_dir), "ingest", "text", str(text_path)])

            with (
                patch("ibanker_ai.cli.load_deepseek_config", return_value=Mock(api_key="key")),
                patch("ibanker_ai.cli.DeepSeekClient", return_value=fake_client),
                redirect_stdout(StringIO()) as output,
            ):
                code = run(["--data-dir", str(data_dir), "ask", "--llm", "机器人"])

            self.assertEqual(code, 2)
            self.assertIn("DeepSeek 请求失败", output.getvalue())

    def test_render_home_contains_documents_and_digest(self) -> None:
        html = render_home(documents_count=2, digest_count=1)

        self.assertIn("ibanker-ai", html)
        self.assertIn("资料数量", html)
        self.assertIn("简报条目", html)


if __name__ == "__main__":
    unittest.main()
