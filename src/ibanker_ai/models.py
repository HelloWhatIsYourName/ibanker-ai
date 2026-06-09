from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    source_type: str
    source_ref: str
    content: str
    author: str = ""
    created_at: str = ""
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Citation:
    doc_id: str
    title: str
    locator: str
    snippet: str


@dataclass(frozen=True)
class Answer:
    text: str
    citations: list[Citation] = field(default_factory=list)


@dataclass(frozen=True)
class DigestItem:
    title: str
    category: str
    priority: int
    reason: str
    citations: list[Citation] = field(default_factory=list)
