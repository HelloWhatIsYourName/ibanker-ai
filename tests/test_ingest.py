import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ibanker_ai.ingest import MissingPdfDependencyError, ingest_pdf_file, ingest_text_file


class IngestTests(unittest.TestCase):
    def test_ingest_text_file_creates_document_from_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "note.txt"
            path.write_text("机器人板块订单改善。", encoding="utf-8")

            document = ingest_text_file(path, source_type="article")

            self.assertEqual(document.title, "note")
            self.assertEqual(document.source_type, "article")
            self.assertEqual(document.source_ref, str(path))
            self.assertIn("机器人", document.content)

    def test_ingest_pdf_file_reports_missing_pypdf_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "report.pdf"
            path.write_bytes(b"%PDF-1.4")

            with patch.dict("sys.modules", {"pypdf": None}):
                with self.assertRaises(MissingPdfDependencyError) as ctx:
                    ingest_pdf_file(path)

            self.assertIn("pypdf", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
