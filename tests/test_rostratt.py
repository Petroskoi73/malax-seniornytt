import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup
from src import main


class RostrattTests(unittest.TestCase):

    def test_extract_keeps_event_dates(self):
        """Evenemangsdatum får inte försvinna vid HTML-extraktion."""

        html = """
        <html>
        <body>
            <main>
                <h1>Körer och musik</h1>

                <section>
                    <h2>Kören Rösträtt</h2>

                    <div class="event-date">
                        tor 22.10–tor 10.12.2026
                    </div>

                    <p>
                        Kören Rösträtt träffas i Malax kyrka.
                        Alla som tycker om att sjunga är välkomna.
                        Vi sjunger psalmer och andliga sånger
                        tillsammans under höstterminen.
                    </p>

                    <p>
                        Kaffe serveras klockan 14.30.
                        Sången börjar klockan 15.00.
                    </p>
                </section>
            </main>
        </body>
        </html>
        """

        soup = BeautifulSoup(html, "html.parser")

        source = {
            "name": "Malax församling"
        }

        with patch.object(main, "fetch", return_value=soup):

            article = main.extract(
                "https://example.com/rostratt",
                "Kören Rösträtt",
                source
            )

        self.assertIsNotNone(article)

        text = article["text"]

        self.assertIn("22.10", text)
        self.assertIn("10.12.2026", text)
        self.assertIn("Malax kyrka", text)


if __name__ == "__main__":
    unittest.main()
