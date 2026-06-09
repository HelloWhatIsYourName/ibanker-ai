import tempfile
import unittest
from pathlib import Path

from ibanker_ai.models import Document
from ibanker_ai.storage import ResearchStore


class StorageTests(unittest.TestCase):
    def test_add_and_list_documents(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = ResearchStore(Path(tmpdir) / "ra.db")
            document = Document(
                doc_id="doc-1",
                title="机器人行业更新",
                source_type="article",
                source_ref="manual",
                content="机器人行业订单改善。",
                author="analyst",
            )

            store.add_document(document)

            documents = store.list_documents()
            self.assertEqual(len(documents), 1)
            self.assertEqual(documents[0].title, "机器人行业更新")
            self.assertEqual(documents[0].author, "analyst")

    def test_search_documents_returns_relevant_citations(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = ResearchStore(Path(tmpdir) / "ra.db")
            store.add_document(
                Document(
                    doc_id="doc-1",
                    title="半导体风险",
                    source_type="transcript",
                    source_ref="bilibili://1",
                    content="半导体库存风险仍然存在，但先进封装需求改善。",
                )
            )
            store.add_document(
                Document(
                    doc_id="doc-2",
                    title="消费行业",
                    source_type="article",
                    source_ref="manual",
                    content="消费行业渠道库存下降。",
                )
            )

            citations = store.search("半导体", limit=5)

            self.assertEqual(len(citations), 1)
            self.assertEqual(citations[0].doc_id, "doc-1")
            self.assertIn("半导体", citations[0].snippet)

    def test_search_natural_chinese_question_extracts_relevant_keyword(self) -> None:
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

            citations = store.search("最近哪些人提到了机器人？", limit=5)

            self.assertEqual(len(citations), 1)
            self.assertEqual(citations[0].doc_id, "doc-1")


if __name__ == "__main__":
    unittest.main()
