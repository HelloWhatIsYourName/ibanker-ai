from __future__ import annotations

import hashlib
from pathlib import Path

from ibanker_ai.models import Document
from ibanker_ai.transcribe import TranscriptionResult


class MissingPdfDependencyError(RuntimeError):
    pass


def ingest_text_file(
    path: Path | str,
    *,
    source_type: str = "article",
    title: str | None = None,
    author: str = "",
) -> Document:
    file_path = Path(path)
    content = file_path.read_text(encoding="utf-8")
    return _document_from_content(
        title=title or file_path.stem,
        source_type=source_type,
        source_ref=str(file_path),
        content=content,
        author=author,
    )


def ingest_transcript_file(path: Path | str, *, title: str | None = None) -> Document:
    return ingest_text_file(path, source_type="transcript", title=title)


def ingest_transcription_result(
    result: TranscriptionResult,
    *,
    title: str,
    source_type: str,
    source_ref: str,
) -> Document:
    content = _format_transcription(result)
    return _document_from_content(
        title=title,
        source_type=source_type,
        source_ref=source_ref,
        content=content,
    )


def ingest_pdf_file(path: Path | str, *, title: str | None = None) -> Document:
    file_path = Path(path)
    try:
        from pypdf import PdfReader
    except Exception as exc:  # pragma: no cover - exact import error varies
        raise MissingPdfDependencyError(
            "PDF ingestion requires optional dependency 'pypdf'. Install with: pip install -e '.[pdf]'"
        ) from exc

    reader = PdfReader(str(file_path))
    pages: list[str] = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append(f"[p.{index}]\n{text.strip()}")

    return _document_from_content(
        title=title or file_path.stem,
        source_type="pdf",
        source_ref=str(file_path),
        content="\n\n".join(pages),
    )


def _document_from_content(
    *,
    title: str,
    source_type: str,
    source_ref: str,
    content: str,
    author: str = "",
) -> Document:
    digest = hashlib.sha1(f"{source_type}:{source_ref}:{content}".encode("utf-8")).hexdigest()
    return Document(
        doc_id=digest[:16],
        title=title,
        source_type=source_type,
        source_ref=source_ref,
        content=content.strip(),
        author=author,
    )


def _format_transcription(result: TranscriptionResult) -> str:
    if not result.segments:
        return result.text
    lines = [result.text, ""]
    for segment in result.segments:
        lines.append(f"[{segment.start:.1f}-{segment.end:.1f}] {segment.text}")
    return "\n".join(line for line in lines if line.strip())
