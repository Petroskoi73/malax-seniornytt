import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup
from src import main


class RostrattTests(unittest.TestCase):

        def test_activity_expiration_decision(self):
        """Kontrollera datum mot en bestämd testdag."""

        from datetime import date

        today = date(2026, 12, 28)

        examples = [
            ("22.10–10.12.2026", True),
            ("20.1–19.5.2027", False),
            ("20.1–19.5", None),
        ]

        for text, expected in examples:

            with self.subTest(text=text):

                end_date = main.activity_end_date(text)

                if end_date is None:
                    expired = None
                else:
                    expired = end_date < today

                self.assertEqual(expired, expected)
                
    def test_inspect_real_html(self):
        """Undersök HTML-strukturen kring Rösträtt."""

        url = "https://malaxforsamling.fi/verksamhet/unga-vuxna/"

        soup = main.fetch(url)

        for element in soup.find_all(string=True):

            if "Rösträtt" not in element:
                continue

            parent = element.parent

            print("\n=== RÖSTRÄTT HITTAD ===")

            for level in range(4):

                if parent is None:
                    break

                print(f"\nNIVÅ {level}")
                print("TAGG:", parent.name)
                print("KLASS:", parent.get("class"))
                print("HTML:")
                print(str(parent)[:2000])

                parent = parent.parent

            print("\n====================")
    def test_real_church_page(self):
        """Kontrollera verklig HTML från Malax församling."""

        url = "https://malaxforsamling.fi/verksamhet/unga-vuxna/"

        soup = main.fetch(url)

        section = main.find_activity_section(
            soup,
            "Kören Rösträtt"
        )

        self.assertIsNotNone(
            section,
            "Kunde inte hitta Rösträtts egen sektion"
        )

        text = section.get_text(" ", strip=True)

        print("\n--- RÖSTRÄTT ---")
        print(text[:1000])
        print("----------------\n")

        self.assertIn("19.5.2027", text)

        self.assertNotIn("16.12.2026", text)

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

    def test_choirs_are_kept_separate(self):

        html = """
        <main>
            <section>
                <h2>Kören Rösträtt</h2>
                <div>22.10–10.12.2026</div>
                <p>
                    Kören Rösträtt sjunger i Malax kyrka.
                </p>
            </section>

            <section>
                <h2>En annan kör</h2>
                <div>15.01.2027</div>
                <p>
                    Den andra kören träffas i Petalax.
                </p>
            </section>
        </main>
        """

        soup = BeautifulSoup(html, 'html.parser')

        section = main.find_activity_section(
            soup,
            'Kören Rösträtt'
        )

        self.assertIsNotNone(section)

        text = section.get_text(' ', strip=True)

        self.assertIn('10.12.2026', text)

        self.assertNotIn('15.01.2027', text)

        self.assertNotIn('Petalax', text)

if __name__ == "__main__":
    unittest.main()
