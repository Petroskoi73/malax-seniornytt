"""Integration test: news, contacts, then reference cards in generated HTML."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import main


class PageSectionOrderTests(unittest.TestCase):
    def test_news_before_contacts_before_references(self):
        items = [
            {
                "title": "Aktuell vårdnyhet",
                "source": "Malax kommun",
                "url": "https://example.org/nyhet",
                "date": "2026-12-20",
                "first_seen": "2026-12-20",
                "category": "Vård och service",
                "content_type": "news",
                "summary": "Aktuell information.",
            },
            {
                "title": "Servicenummer",
                "source": "Österbottens välfärdsområde",
                "url": "https://example.org/nummer",
                "date": None,
                "first_seen": "2026-12-20",
                "category": "Vård och service",
                "content_type": "reference",
                "summary": "Praktisk kontaktinformation.",
            },
        ]
        contacts_html = '<section id="test-contacts">Telefonnummer</section>'
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "index.html"
            with (
                patch.object(main, "SITE", output),
                patch.object(main.contacts, "load_contacts", return_value=[]),
                patch.object(main.contacts, "render_contacts", return_value=contacts_html),
            ):
                main.render(items, "2026-12-30")
            page = output.read_text(encoding="utf-8")

        news_at = page.find('id="articles"')
        contacts_at = page.find('id="test-contacts"')
        references_at = page.find('class="references"')
        self.assertGreaterEqual(news_at, 0, "Nyhetssektionen saknas")
        self.assertGreaterEqual(contacts_at, 0, "Telefonsektionen saknas")
        self.assertGreaterEqual(references_at, 0, "Bra att veta saknas")
        self.assertLess(news_at, contacts_at)
        self.assertLess(contacts_at, references_at)
        self.assertIn("Aktuell vårdnyhet", page)
        self.assertIn("Servicenummer", page)
        self.assertEqual(page.count("Aktuell vårdnyhet"), 1)
        self.assertEqual(page.count("Servicenummer"), 1)


if __name__ == "__main__":
    unittest.main()
