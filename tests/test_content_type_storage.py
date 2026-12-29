"""Testa content_type utan att läsa eller skriva riktiga JSON-filer."""
import unittest
from unittest.mock import patch

from src import queue


class ContentTypeStorageTests(unittest.TestCase):
    def test_reference_is_saved(self):
        pending = [{
            "id": "fees-test", "title": "Klient- och patientfakturering",
            "url": "https://example.com/fees", "status": "pending",
        }]
        saved_articles = []
        saved_pending = []
        with (
            patch.object(queue.storage, "load_pending", return_value=pending),
            patch.object(queue.storage, "load_articles", return_value=[]),
            patch.object(queue.storage, "save_articles", side_effect=lambda data: saved_articles.append([dict(a) for a in data])),
            patch.object(queue.storage, "save_pending", side_effect=lambda data: saved_pending.append([dict(a) for a in data])),
        ):
            queue.record_verdict(
                "fees-test", True,
                ["Information om klientavgifter finns hos välfärdsområdet."],
                "Vård och service", content_type="reference",
                date_confidence="not_applicable",
            )
        self.assertEqual(len(saved_articles), 1)
        article = saved_articles[0][0]
        self.assertEqual(article["content_type"], "reference")
        self.assertEqual(article["category"], "Vård och service")
        self.assertEqual(article["status"], "approved")
        self.assertEqual(saved_pending[-1], [])

    def test_invalid_content_type_is_rejected_without_saving(self):
        with (
            patch.object(queue.storage, "load_pending") as load_pending,
            patch.object(queue.storage, "save_articles") as save_articles,
            patch.object(queue.storage, "save_pending") as save_pending,
        ):
            with self.assertRaises(ValueError):
                queue.record_verdict(
                    "fees-test", True, ["En punkt"],
                    "Vård och service", content_type="unknown",
                )
            save_articles.assert_not_called()
            save_pending.assert_not_called()
            load_pending.assert_not_called()

    def test_older_call_defaults_to_news(self):
        pending = [{"id": "old-test", "status": "pending"}]
        saved = []
        with (
            patch.object(queue.storage, "load_pending", return_value=pending),
            patch.object(queue.storage, "load_articles", return_value=[]),
            patch.object(queue.storage, "save_articles", side_effect=lambda data: saved.extend([dict(a) for a in data])),
            patch.object(queue.storage, "save_pending"),
        ):
            queue.record_verdict("old-test", True, ["Kort sammanfattning"], "Övrigt")
        self.assertEqual(saved[0]["content_type"], "news")


if __name__ == "__main__":
    unittest.main()
