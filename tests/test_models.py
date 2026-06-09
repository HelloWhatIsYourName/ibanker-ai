import unittest

from ibanker_ai.models import Answer, Citation, DigestItem, Document


class ModelTests(unittest.TestCase):
    def test_document_defaults_keep_metadata_empty(self) -> None:
        document = Document(
            doc_id="doc-1",
            title="机器人行业观点",
            source_type="article",
            source_ref="manual",
            content="机器人板块景气度提升。",
        )

        self.assertEqual(document.author, "")
        self.assertEqual(document.metadata, {})

    def test_answer_holds_citations(self) -> None:
        citation = Citation(
            doc_id="doc-1",
            title="机器人行业观点",
            locator="p.1",
            snippet="机器人板块景气度提升。",
        )
        answer = Answer(text="有一条相关材料。", citations=[citation])

        self.assertEqual(answer.citations[0].locator, "p.1")

    def test_digest_item_has_priority_and_reason(self) -> None:
        item = DigestItem(
            title="风险：需求低于预期",
            category="risk",
            priority=80,
            reason="材料明确提到订单风险。",
            citations=[],
        )

        self.assertEqual(item.category, "risk")
        self.assertEqual(item.priority, 80)


if __name__ == "__main__":
    unittest.main()
