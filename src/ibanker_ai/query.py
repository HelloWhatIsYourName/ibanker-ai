from __future__ import annotations

from ibanker_ai.models import Answer
from ibanker_ai.storage import ResearchStore


def answer_question(store: ResearchStore, question: str, limit: int = 5) -> Answer:
    citations = store.search(question, limit=limit)
    if not citations:
        return Answer(text="没有找到可引用的本地材料。请先导入相关视频转写、研报或文章。")

    lines = [f"找到 {len(citations)} 条相关材料："]
    for index, citation in enumerate(citations, start=1):
        lines.append(f"{index}. {citation.title}：{citation.snippet}")
    lines.append("当前回答基于本地检索结果生成；需要投资结论时应结合行情因子和人工判断。")
    return Answer(text="\n".join(lines), citations=citations)
