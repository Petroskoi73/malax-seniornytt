"""Tester för Bra att veta-sektionen. Inga filer eller nätverksanrop."""
import unittest

from src.main import render_references


class ReferenceRenderTests(unittest.TestCase):
    def test_only_references_are_shown(self):
        items = [
            {"title": "Klientavgifter", "content_type": "reference", "bullets": ["Information om avgifter."], "url": "https://example.com/avgifter"},
            {"title": "Aktuell vårdnyhet", "content_type": "news", "summary": "Nyhet", "url": "https://example.com/nyhet"},
        ]
        result = render_references(items)
        self.assertIn("Bra att veta", result)
        self.assertIn("Klientavgifter", result)
        self.assertIn("Information om avgifter.", result)
        self.assertNotIn("Aktuell vårdnyhet", result)

    def test_html_is_escaped(self):
        result = render_references([{
            "title": "Avgifter <script>alert(1)</script>",
            "content_type": "reference",
            "bullets": ["Vård & service <viktigt>"],
            "url": "https://example.com/?a=1&b=2",
        }])
        self.assertNotIn("<script>", result)
        self.assertIn("&lt;script&gt;", result)
        self.assertIn("Vård &amp; service &lt;viktigt&gt;", result)
        self.assertIn("a=1&amp;b=2", result)

    def test_non_https_links_are_not_rendered(self):
        result = render_references([{
            "title": "Osäker länk", "content_type": "reference",
            "summary": "Text", "url": "javascript:alert(1)",
        }])
        self.assertEqual(result, "")

    def test_empty_and_unclassified_lists(self):
        self.assertEqual(render_references([]), "")
        self.assertEqual(render_references([{"title": "Äldre artikel", "url": "https://example.com"}]), "")

    def test_at_most_five_cards(self):
        items = [
            {"title": f"Informationssida {n}", "content_type": "reference",
             "summary": "Kort beskrivning", "url": f"https://example.com/{n}"}
            for n in range(7)
        ]
        result = render_references(items)
        self.assertEqual(result.count('class="reference-card"'), 5)
        self.assertNotIn("Informationssida 6", result)

    def test_summary_fallback_when_no_bullets(self):
        result = render_references([{
            "title": "Servicehandledning", "content_type": "reference",
            "summary": "Hjälp med servicefrågor.", "url": "https://example.com/service",
        }])
        self.assertIn("Hjälp med servicefrågor.", result)


if __name__ == "__main__":
    unittest.main()
