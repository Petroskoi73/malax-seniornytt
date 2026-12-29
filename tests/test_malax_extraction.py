import unittest

from src import main


class MalaxExtractionTests(unittest.TestCase):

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
