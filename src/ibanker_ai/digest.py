from __future__ import annotations

from ibanker_ai.models import Citation, DigestItem
from ibanker_ai.storage import ResearchStore

RISK_KEYWORDS = ("风险", "低于预期", "下修", "承压", "警惕", "库存")
OPPORTUNITY_KEYWORDS = ("机会", "改善", "超预期", "上修", "增长", "关注")


def build_digest(store: ResearchStore, limit: int = 10) -> list[DigestItem]:
    documents = store.list_documents()
    items: list[DigestItem] = []
    for document in documents:
        risk_score = _score(document.content, RISK_KEYWORDS)
        opportunity_score = _score(document.content, OPPORTUNITY_KEYWORDS)
        citation = Citation(
            doc_id=document.doc_id,
            title=document.title,
            locator="document",
            snippet=document.content[:160].strip(),
        )
        if risk_score:
            items.append(
                DigestItem(
                    title=f"风险：{document.title}",
                    category="risk",
                    priority=min(100, 50 + risk_score * 15),
                    reason="材料中出现风险、低于预期、承压或库存等风险线索。",
                    citations=[citation],
                )
            )
        if opportunity_score:
            items.append(
                DigestItem(
                    title=f"机会：{document.title}",
                    category="opportunity",
                    priority=min(100, 50 + opportunity_score * 15),
                    reason="材料中出现机会、改善、超预期、上修或增长等积极线索。",
                    citations=[citation],
                )
            )

    return sorted(items, key=lambda item: item.priority, reverse=True)[:limit]


def _score(text: str, keywords: tuple[str, ...]) -> int:
    return sum(1 for keyword in keywords if keyword in text)
