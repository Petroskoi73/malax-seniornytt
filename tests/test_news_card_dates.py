"""Tests first: desired date label for Seniornytt news cards.
Requires a future format_news_card_date(item) function in src.main.
"""
import unittest
from src import main


class NewsCardDateTests(unittest.TestCase):
    def test_publication_date_takes_priority(self):
        item = {
            "date": "2026-12-20",
            "event_date": "2027-01-01",
            "date_confidence": "confirmed",
        }
        self.assertEqual(main.format_news_card_date(item), "2026-12-20")

    def test_confirmed_start_date_when_publication_date_missing(self):
        item = {
            "date": None,
            "event_date": "2027-01-01",
            "date_confidence": "confirmed",
        }
        self.assertEqual(main.format_news_card_date(item), "Gäller från 1 januari 2027")

    def test_missing_both_dates(self):
        item = {"date": None, "event_date": None, "date_confidence": "not_applicable"}
        self.assertEqual(main.format_news_card_date(item), "Datum saknas")


if __name__ == "__main__":
    unittest.main()
