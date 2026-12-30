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
            'event_date': '2027-01-20',
            'event_end_date': '2027-05-19',
            'date_confidence': 'confirmed'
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

    def test_confirmed_activity_period(self):
        item = {
            'category': 'Aktiviteter',
            'event_date': '2027-01-20',
            'event_end_date': '2027-05-19',
            'date_confidence': 'confirmed'
        }

        self.assertTrue(
            should_display(item, self.today)
        )

    def test_expired_activity_period(self):
        item = {
            'category': 'Aktiviteter',
            'event_date': '2026-10-22',
            'event_end_date': '2026-12-10',
            'date_confidence': 'confirmed'
        }

        self.assertFalse(
            should_display(item, self.today)
        )

    def test_uncertain_activity(self):
        item = {
            'category': 'Aktiviteter',
            'event_date': '2026-12-23',
            'event_end_date': '2027-01-06',
            'date_confidence': 'uncertain'
        }

        self.assertFalse(
            should_display(item, self.today)
        )

if __name__ == '__main__':
    unittest.main()
