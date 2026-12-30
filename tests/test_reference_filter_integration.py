"""Integration tests for phase 1 of src.main.run().
No network, Gemini, queue writes or site generation. Tests are intentionally
written before wiring is_reference_candidate() into run().
"""
import unittest
from unittest.mock import patch
from src import main


class StopBeforeAI(Exception):
    """Stop run() immediately after the collection phase."""


class ReferenceFilterIntegrationTests(unittest.TestCase):
    CUTOFF_OLD = "2021-10-28"

    def check_candidate(self, title, date, text, expected_enqueues):
        article = {
            "id": "integration-test-id",
            "title": title,
            "text": text,
            "date": date,
            "url": "https://example.org/integration-test",
            "source": "Testkälla",
        }
        with (
            patch.object(main, "CONFIG", {"sources": ["Testkälla"]}),
            patch.object(main, "candidates", return_value=[(article["url"], title)]),
            patch.object(main, "extract", return_value=article),
            patch.object(main.storage, "load_articles", return_value=[]),
            patch.object(main.storage, "load_pending", return_value=[]),
            patch.object(main.queue, "enqueue", return_value=True) as enqueue,
            patch.object(main.queue, "next_articles", side_effect=StopBeforeAI),
        ):
            with self.assertRaises(StopBeforeAI):
                main.run()
        self.assertEqual(enqueue.call_count, expected_enqueues)

    def test_old_reference_reaches_queue(self):
        self.check_candidate("Socialvårdstjänster", self.CUTOFF_OLD, "Allmän serviceinformation", 1)

    def test_undated_reference_reaches_queue(self):
        self.check_candidate("FPA-taxi", None, "Information om vårdtransport", 1)

    def test_old_unrelated_article_stays_rejected(self):
        self.check_candidate("Gammalt kommunalt meddelande", self.CUTOFF_OLD, "Övrig information", 0)

    def test_new_unrelated_article_stays_rejected(self):
        self.check_candidate("Reflexjakt i Pixne", "2026-12-20", "Familjeäventyr med reflexbana", 0)


if __name__ == "__main__":
    unittest.main()
