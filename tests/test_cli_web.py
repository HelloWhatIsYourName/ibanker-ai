import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from ibanker_ai.cli import build_parser, run
from ibanker_ai.web import render_home


class CliWebTests(unittest.TestCase):
    def test_cli_parser_includes_core_commands(self) -> None:
        parser = build_parser()
        help_text = parser.format_help()

        self.assertIn("ingest", help_text)
        self.assertIn("ask", help_text)
        self.assertIn("digest", help_text)
        self.assertIn("web", help_text)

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

    def test_render_home_contains_documents_and_digest(self) -> None:
        html = render_home(documents_count=2, digest_count=1)

        self.assertIn("ibanker-ai", html)
        self.assertIn("资料数量", html)
        self.assertIn("简报条目", html)


if __name__ == "__main__":
    unittest.main()
