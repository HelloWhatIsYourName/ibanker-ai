from __future__ import annotations

from typing import Protocol

from ibanker_ai.models import Answer
from ibanker_ai.storage import ResearchStore


class CompletionClient(Protocol):
    def complete(self, prompt: str, *, system_prompt: str = "") -> str:
        pass


def answer_question(store: ResearchStore, question: str, limit: int = 5) -> Answer:
    citations = store.search(question, limit=limit)
    if not citations:
        return Answer(text="没有找到可引用的本地材料。请先导入相关视频转写、研报或文章。")

    lines = [f"找到 {len(citations)} 条相关材料："]
    for index, citation in enumerate(citations, start=1):
        lines.append(f"{index}. {citation.title}：{citation.snippet}")
    lines.append("当前回答基于本地检索结果生成；需要投资结论时应结合行情因子和人工判断。")
    return Answer(text="\n".join(lines), citations=citations)


def answer_question_with_llm(
    store: ResearchStore,
    question: str,
    *,
    client: CompletionClient,
    limit: int = 5,
) -> Answer:
    local_answer = answer_question(store, question, limit=limit)
    if not local_answer.citations:
        return local_answer

    context = "\n".join(
        f"[{index}] {citation.title} {citation.locator}: {citation.snippet}"
        for index, citation in enumerate(local_answer.citations, start=1)
    )
    prompt = f"""请基于以下本地材料回答问题。不要编造材料外的事实。

问题：
{question}

本地材料：
{context}

输出要求：
1. 区分事实、推断和建议。
2. 说明主要机会和风险。
3. 引用材料编号。
"""
    response = client.complete(
        prompt,
        system_prompt="你是一个严谨的投研助理，只能基于给定材料做分析。",
    )
    return Answer(text=response, citations=local_answer.citations)
