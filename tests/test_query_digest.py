import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from ibanker_ai.digest import build_digest
from ibanker_ai.models import Document
from ibanker_ai.query import answer_question, answer_question_with_llm
from ibanker_ai.storage import ResearchStore


class QueryDigestTests(unittest.TestCase):
    def test_answer_question_returns_citation_backed_result(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = ResearchStore(Path(tmpdir) / "ra.db")
            store.add_document(
                Document(
                    doc_id="doc-1",
                    title="机器人行业观点",
                    source_type="article",
                    source_ref="manual",
                    content="机器人板块订单改善，海外需求可能超预期。",
                )
            )

            answer = answer_question(store, "机器人")

            self.assertIn("找到 1 条", answer.text)
            self.assertEqual(answer.citations[0].title, "机器人行业观点")

    def test_answer_question_reports_when_no_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = ResearchStore(Path(tmpdir) / "ra.db")

            answer = answer_question(store, "半导体")

            self.assertIn("没有找到", answer.text)
            self.assertEqual(answer.citations, [])

    def test_answer_question_with_llm_uses_local_citations_as_context(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = ResearchStore(Path(tmpdir) / "ra.db")
            store.add_document(
                Document(
                    doc_id="doc-1",
                    title="机器人机会",
                    source_type="article",
                    source_ref="manual",
                    content="机器人订单改善，盈利上修机会值得关注。",
                )
            )
            client = Mock()
            client.complete.return_value = "基于材料，机器人机会来自订单改善。"

            answer = answer_question_with_llm(store, "机器人机会是什么？", client=client)

            self.assertIn("机器人机会", answer.text)
            self.assertEqual(answer.citations[0].title, "机器人机会")
            prompt = client.complete.call_args.args[0]
            self.assertIn("机器人订单改善", prompt)

    def test_build_digest_identifies_risk_and_opportunity(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = ResearchStore(Path(tmpdir) / "ra.db")
            store.add_document(
                Document(
                    doc_id="doc-1",
                    title="新能源风险",
                    source_type="transcript",
                    source_ref="bilibili://1",
                    content="新能源需求低于预期，库存风险需要警惕。",
                )
            )
            store.add_document(
                Document(
                    doc_id="doc-2",
                    title="机器人机会",
                    source_type="article",
                    source_ref="manual",
                    content="机器人订单改善，盈利上修机会值得关注。",
                )
            )

            digest = build_digest(store)

            categories = {item.category for item in digest}
            self.assertIn("risk", categories)
            self.assertIn("opportunity", categories)


if __name__ == "__main__":
    unittest.main()
