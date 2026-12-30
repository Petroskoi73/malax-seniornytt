import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import main


class TestReferenceIntegration(unittest.TestCase):

    def test_references_separated_from_news(self):
        articles = [
            {
                "title": "Klient- och patientfakturering",
                "source": "Österbottens välfärdsområde",
                "url": "https://example.com/fakturering",
                "content_type": "reference",
                "category": "Vård och service",
                "summary": "Information om fakturering.",
                "date": "2026-12-20",
                "first_seen": "2026-12-20",
            },
            {
                "title": "Ny vårdnyhet",
                "source": "Malax kommun",
                "url": "https://example.com/nyhet",
                "content_type": "news",
                "category": "Vård och service",
                "summary": "En aktuell nyhet.",
                "date": "2026-12-21",
                "first_seen": "2026-12-21",
            },
        ]

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "index.html"

            with patch.object(main, "SITE", output):
                with patch.object(
                    main.contacts,
                    "render_contacts",
                    return_value=""
                ):
                    with patch.object(
                        main.contacts,
                        "load_contacts",
                        return_value=[]
                    ):
                        main.render(articles, "2026-12-21")

            html = output.read_text(encoding="utf-8")

        self.assertIn("Bra att veta", html)

        # Referensartikeln ska finnas exakt en gång.
        self.assertEqual(
            html.count("Klient- och patientfakturering"),
            1
        )

        # Nyheten ska också finnas exakt en gång.
        self.assertEqual(
            html.count("Ny vårdnyhet"),
            1
        )

        # Kontrollera att artiklarna hamnat rätt.
        self.assertIn(
            '<article class="reference-card">',
            html
        )

        self.assertIn(
            '<article class="card"',
            html
        )


if __name__ == "__main__":
    unittest.main()
