import unittest
from unittest.mock import patch

from src import queue


class EventStorageTests(unittest.TestCase):

    def test_event_date_is_preserved(self):
        """Kontrollera att evenemangsdatum sparas."""

        pending = [{
            "id": "test-rostratt",
            "title": "Kören Rösträtt",
            "source": "Malax församling",
            "url": "https://example.com/rostratt",
            "status": "pending"
        }]

        approved = []

        saved_articles = []
        saved_pending = []

        def save_articles(data):
            saved_articles.append(data)

        def save_pending(data):
            saved_pending.append(data)

        with (
            patch.object(
                queue.storage,
                "load_pending",
                return_value=pending
            ),
            patch.object(
                queue.storage,
                "load_articles",
                return_value=approved
            ),
            patch.object(
                queue.storage,
                "save_articles",
                side_effect=save_articles
            ),
            patch.object(
                queue.storage,
                "save_pending",
                side_effect=save_pending
            )
        ):

            queue.record_verdict(
                "test-rostratt",
                True,
                ["Kören träffas i Malax kyrka."],
                "Aktiviteter",
                event_date="2027-05-19"
            )

        self.assertEqual(len(saved_articles), 1)

        article = saved_articles[0][0]

        self.assertEqual(
            article["event_date"],
            "2027-05-19"
        )

        self.assertEqual(
            article["status"],
            "approved"
        )

        self.assertEqual(
            article["category"],
            "Aktiviteter"
        )

        self.assertEqual(
            saved_pending[-1],
            []
        )


if __name__ == "__main__":
    unittest.main()
