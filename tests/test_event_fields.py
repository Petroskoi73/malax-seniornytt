"""Kontrollerar att tre datumfält följer med från kön till artikelhistoriken."""
import unittest
from unittest.mock import patch

from src import queue


class EventFieldsTests(unittest.TestCase):
    def test_approved_article_preserves_all_date_fields(self):
        pending = [{
            "id": "rostratt-test",
            "url": "https://example.com/rostratt",
            "title": "Kören Rösträtt",
            "source": "Malax församling",
            "status": "pending",
        }]
        saved_articles = []
        saved_pending = []

        with (
            patch.object(queue.storage, "load_pending", return_value=pending),
            patch.object(queue.storage, "load_articles", return_value=[]),
            patch.object(queue.storage, "save_articles", side_effect=lambda data: saved_articles.append([dict(x) for x in data])),
            patch.object(queue.storage, "save_pending", side_effect=lambda data: saved_pending.append([dict(x) for x in data])),
        ):
            queue.record_verdict(
                "rostratt-test",
                True,
                ["Kören träffas i Malax kyrka.", "Verksamheten pågår under vårterminen."],
                "Aktiviteter",
                event_date="2027-01-20",
                event_end_date="2027-05-19",
                date_confidence="confirmed",
            )

        self.assertEqual(len(saved_articles), 1)
        self.assertEqual(len(saved_articles[0]), 1)
        article = saved_articles[0][0]
        self.assertEqual(article["event_date"], "2027-01-20")
        self.assertEqual(article["event_end_date"], "2027-05-19")
        self.assertEqual(article["date_confidence"], "confirmed")
        self.assertEqual(article["category"], "Aktiviteter")
        self.assertEqual(article["status"], "approved")
        self.assertEqual(saved_pending[-1], [])

    def test_uncertain_dates_are_preserved_as_uncertain(self):
        pending = [{"id": "jul-test", "status": "pending", "title": "Jul i Malax"}]
        saved = []
        with (
            patch.object(queue.storage, "load_pending", return_value=pending),
            patch.object(queue.storage, "load_articles", return_value=[]),
            patch.object(queue.storage, "save_articles", side_effect=lambda data: saved.extend([dict(x) for x in data])),
            patch.object(queue.storage, "save_pending"),
        ):
            queue.record_verdict(
                "jul-test", True, ["Reflexjakt under jullovet."], "Aktiviteter",
                event_date="2026-12-23", event_end_date="2027-01-06",
                date_confidence="uncertain",
            )
        self.assertEqual(saved[0]["event_end_date"], "2027-01-06")
        self.assertEqual(saved[0]["date_confidence"], "uncertain")


if __name__ == "__main__":
    unittest.main()
