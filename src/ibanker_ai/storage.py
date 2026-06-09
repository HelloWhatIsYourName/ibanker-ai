from __future__ import annotations

import sqlite3
import re
from contextlib import contextmanager
from pathlib import Path
from collections.abc import Iterator

from ibanker_ai.models import Citation, Document


class ResearchStore:
    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        conn = self._connect()
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    doc_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    source_ref TEXT NOT NULL,
                    content TEXT NOT NULL,
                    author TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL DEFAULT ''
                )
                """
            )

    def add_document(self, document: Document) -> None:
        with self._connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO documents (
                    doc_id, title, source_type, source_ref, content, author, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    document.doc_id,
                    document.title,
                    document.source_type,
                    document.source_ref,
                    document.content,
                    document.author,
                    document.created_at,
                ),
            )

    def list_documents(self) -> list[Document]:
        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT doc_id, title, source_type, source_ref, content, author, created_at
                FROM documents
                ORDER BY rowid DESC
                """
            ).fetchall()
        return [self._row_to_document(row) for row in rows]

    def search(self, query: str, limit: int = 5) -> list[Citation]:
        terms = _extract_terms(query)
        if not any(terms):
            return []

        where = " OR ".join(["content LIKE ? OR title LIKE ?" for _ in terms])
        params: list[str] = []
        for term in terms:
            pattern = f"%{term}%"
            params.extend([pattern, pattern])

        with self._connection() as conn:
            rows = conn.execute(
                f"""
                SELECT doc_id, title, content
                FROM documents
                WHERE {where}
                ORDER BY rowid DESC
                LIMIT ?
                """,
                [*params, limit],
            ).fetchall()

        return [
            Citation(
                doc_id=row["doc_id"],
                title=row["title"],
                locator="document",
                snippet=_make_snippet(row["content"], terms),
            )
            for row in rows
        ]

    @staticmethod
    def _row_to_document(row: sqlite3.Row) -> Document:
        return Document(
            doc_id=row["doc_id"],
            title=row["title"],
            source_type=row["source_type"],
            source_ref=row["source_ref"],
            content=row["content"],
            author=row["author"],
            created_at=row["created_at"],
        )


def _make_snippet(content: str, terms: list[str], radius: int = 80) -> str:
    lowered = content.lower()
    index = -1
    for term in terms:
        index = lowered.find(term.lower())
        if index >= 0:
            break
    if index < 0:
        return content[: radius * 2].strip()

    start = max(index - radius, 0)
    end = min(index + radius, len(content))
    return content[start:end].strip()


def _extract_terms(query: str) -> list[str]:
    raw_terms = [term.strip() for term in re.split(r"\s+", query) if term.strip()]
    cjk_text = "".join(re.findall(r"[\u4e00-\u9fff]+", query))
    cjk_terms: list[str] = []
    for size in (4, 3, 2):
        for index in range(0, max(len(cjk_text) - size + 1, 0)):
            cjk_terms.append(cjk_text[index : index + size])

    seen: set[str] = set()
    terms: list[str] = []
    for term in [*raw_terms, *cjk_terms]:
        normalized = term.strip("？?。，“”、,.;:：")
        if len(normalized) < 2 or normalized in seen:
            continue
        seen.add(normalized)
        terms.append(normalized)
    return terms
