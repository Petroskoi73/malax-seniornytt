import unittest

from src.main import SENIORNYTT_SCHEMA


class GeminiSchemaTests(unittest.TestCase):

    def test_required_fields(self):

        required = SENIORNYTT_SCHEMA["required"]

        expected = [
            "relevant",
            "score",
            "bullets",
            "category",
            "content_type",
            "event_date",
            "event_end_date",
            "date_confidence"
        ]

        self.assertEqual(required, expected)

    def test_date_fields(self):

        properties = SENIORNYTT_SCHEMA["properties"]

        self.assertIn(
            "event_end_date",
            properties
        )

        self.assertTrue(
            properties["event_end_date"]["nullable"]
        )

        self.assertEqual(
            properties["date_confidence"]["enum"],
            [
                "confirmed",
                "uncertain",
                "not_applicable"
            ]
        )
    def test_score_limits(self):

        score = SENIORNYTT_SCHEMA[
            "properties"
        ]["score"]

        self.assertEqual(score["minimum"], 0)
        self.assertEqual(score["maximum"], 100)

    def test_bullet_limit(self):

        bullets = SENIORNYTT_SCHEMA[
            "properties"
        ]["bullets"]

        self.assertEqual(bullets["maxItems"], 3)

    def test_categories(self):

        categories = SENIORNYTT_SCHEMA[
            "properties"
        ]["category"]["enum"]

        self.assertIn("Aktiviteter", categories)
        self.assertIn("Vård och service", categories)

    def test_content_type(self):

        properties = SENIORNYTT_SCHEMA["properties"]

        self.assertIn(
            "content_type",
            properties
        )

        self.assertEqual(
            properties["content_type"]["enum"],
            [
                "news",
                "reference",
                "irrelevant"
            ]
        )

        self.assertIn(
            "content_type",
            SENIORNYTT_SCHEMA["required"]
        )

if __name__ == "__main__":
    unittest.main()
