import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup
from src import main


class WelfareExtractionTests(unittest.TestCase):
    
        def test_real_welfare_news_date(self):
        """Kontrollera datum på en riktig nyhetsartikel."""

        url = (
            "https://osterbottensvalfard.fi/"
            "pauser-i-faktureringen-i-var/"
        )

        source = {
            "name": "Österbottens välfärdsområde"
        }

        article = main.extract(
            url,
            "Pauser i faktureringen i vår",
            source
        )

        self.assertIsNotNone(article)

        print("\n=== NYHETSARTIKEL ===")
        print("Rubrik:", article["title"])
        print("Datum:", article["date"])
        print("Text:", article["text"][:800])

        self.assertEqual(
            article["date"],
            "2025-03-13"
        )
    
    def test_real_welfare_page(self):
        """Undersök extraktion från välfärdsområdets riktiga webbplats."""

        url = (
            "https://osterbottensvalfard.fi/"
            "sa-har-fungerar-vi/"
            "klient-och-patientavgifter/"
        )

        source = {
            "name": "Österbottens välfärdsområde"
        }

        article = main.extract(
            url,
            "Klient- och patientfakturering",
            source
        )

        self.assertIsNotNone(
            article,
            "Ingen artikel kunde extraheras"
        )

        print("\n=== VÄLFÄRDSOMRÅDET ===")

        print("Rubrik:", article["title"])
        print("Datum:", article["date"])
        print("Textlängd:", len(article["text"]))

        print("\nEXTRAHERAD TEXT:")
        print(article["text"][:1500])

        print("\n====================")

        self.assertGreater(
            len(article["text"]),
            100
        )

        self.assertIn(
            "avgift",
            article["text"].lower()
        )
    def test_healthcare_article_extraction(self):
        """Kontrollera att viktig vårdinformation bevaras."""

        html = """
        <html>
        <head>
            <meta property="article:published_time"
                  content="2026-12-15">
        </head>

        <body>
            <nav>
                <a href="/other">Andra nyheter</a>
            </nav>

            <main>
                <article>
                    <h1>Tidsbokning inom hälsovården</h1>

                    <p>
                        Österbottens välfärdsområde erbjuder
                        tidsbokning till hälsovården.
                    </p>

                    <p>
                        Ring 06 218 9000 för bedömning
                        av vårdbehov och tidsbokning.
                    </p>

                    <p>
                        Telefontiderna är måndag till torsdag
                        klockan 8–15 och fredag 8–14.
                    </p>
                </article>
            </main>

            <footer>
                Webbplatsens sidfot
            </footer>
        </body>
        </html>
        """

        soup = BeautifulSoup(html, "html.parser")

        source = {
            "name": "Österbottens välfärdsområde"
        }

        with patch.object(
            main,
            "fetch",
            return_value=soup
        ):
            article = main.extract(
                "https://example.com/healthcare",
                "Tidsbokning inom hälsovården",
                source
            )

        self.assertIsNotNone(article)

        self.assertEqual(
            article["title"],
            "Tidsbokning inom hälsovården"
        )

        self.assertEqual(
            article["date"],
            "2026-12-15"
        )

        self.assertIn(
            "06 218 9000",
            article["text"]
        )

        self.assertIn(
            "8–15",
            article["text"]
        )

        self.assertNotIn(
            "Andra nyheter",
            article["text"]
        )

        self.assertNotIn(
            "Webbplatsens sidfot",
            article["text"]
        )


if __name__ == "__main__":
    unittest.main()
