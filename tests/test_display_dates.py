import unittest
from datetime import date

from src.main import should_display


class DisplayDateTests(unittest.TestCase):

    def setUp(self):
        self.today = date(2026, 12, 28)

    def test_normal_news_without_event_date(self):
        item = {
            'category': 'Vård och service',
            'event_date': None
        }

        self.assertTrue(
            should_display(item, self.today)
        )

    def test_future_activity(self):
        item = {
            'category': 'Aktiviteter',
            'event_date': '2027-05-19'
        }

        self.assertTrue(
            should_display(item, self.today)
        )

    def test_expired_activity(self):
        item = {
            'category': 'Aktiviteter',
            'event_date': '2026-12-10'
        }

        self.assertFalse(
            should_display(item, self.today)
        )

    def test_activity_without_date(self):
        item = {
            'category': 'Aktiviteter',
            'event_date': None
        }

        self.assertFalse(
            should_display(item, self.today)
        )

    def test_invalid_date(self):
        item = {
            'category': 'Aktiviteter',
            'event_date': '2027-99-99'
        }

        self.assertFalse(
            should_display(item, self.today)
        )


if __name__ == '__main__':
    unittest.main()
