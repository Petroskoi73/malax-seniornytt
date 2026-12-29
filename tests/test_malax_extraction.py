import unittest

from src import main


class MalaxExtractionTests(unittest.TestCase):

    def test_christmas_events_extraction(self):
        """Undersök datum och aktiviteter i Jul i Malax 2026."""

        import re

        url = (
            "https://www.malax.fi/nyheter/"
            "jul-i-malax-2026"
        )

        source = {
            "name": "Malax kommun"
        }

        article = main.extract(
            url,
            "Jul i Malax 2026",
            source
        )

        self.assertIsNotNone(
            article,
            "Julartikeln kunde inte extraheras"
        )

        text = article["text"]

        print("\n=== JUL I MALAX 2026 ===")

        print("Rubrik:", article["title"])
        print("Publiceringsdatum:", article["date"])
        print("Textlängd:", len(text))

        print("\nEXTRAHERAD TEXT:")
        print(text[:2000])

        # Leta efter datumliknande uttryck.
        dates = re.findall(
            r'\b\d{1,2}\.\d{1,2}(?:\.\d{4})?',
            text
        )

        print("\nDATUM SOM HITTADES:")
        print(dates[:30])

        print("\n====================")

        self.assertEqual(
            article["title"],
            "Jul i Malax 2026"
        )

        self.assertGreater(
            len(text),
            100
        )

        self.assertIn(
            "reflexjakt",
            text.lower()
        )
    def test_real_malax_news(self):
        """Testa extraktion från Malax kommuns webbplats."""

        url = (
            "https://www.malax.fi/nyheter/"
            "sportotekets-onskelada"
        )

        source = {
            "name": "Malax kommun"
        }

        article = main.extract(
            url,
            "Sportotekets önskelåda",
            source
        )

        self.assertIsNotNone(
            article,
            "Ingen artikel kunde extraheras"
        )

        print("\n=== MALAX KOMMUN ===")

        print("Rubrik:", article["title"])
        print("Datum:", article["date"])
        print("Textlängd:", len(article["text"]))

        print("\nEXTRAHERAD TEXT:")
        print(article["text"][:1500])

        print("\n===================")

        # Kontrollera rubriken.
        self.assertEqual(
            article["title"],
            "Sportotekets önskelåda"
        )

        # Kontrollera publiceringsdatumet.
        self.assertEqual(
            article["date"],
            "2026-12-01"
        )

        # Kontrollera att artikelns ämne finns med.
        self.assertIn(
            "sportotek",
            article["text"].lower()
        )

        # Kontrollera att tillräckligt mycket text hämtas.
        self.assertGreater(
            len(article["text"]),
            100
        )


if __name__ == "__main__":
    unittest.main()
