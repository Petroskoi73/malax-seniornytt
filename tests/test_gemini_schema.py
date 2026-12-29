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
            "event_date"
        ]

        self.assertEqual(required, expected)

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


if __name__ == "__main__":
    unittest.main()
