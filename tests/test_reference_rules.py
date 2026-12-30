"""Characterization tests for the existing Seniornytt v4 heuristic.
No new functions are required in src.main; no network or Gemini calls.
"""
import unittest
from src import main


class ReferenceRuleTests(unittest.TestCase):
    @staticmethod
    def article(title, text="", date=None):
        return {"title": title, "text": text, "date": date}

    def test_fpa_taxi_currently_rejected(self):
        self.assertFalse(main.heuristic(self.article("FPA-taxi", "Information om vårdtransport")))

    def test_patient_rights_currently_rejected(self):
        self.assertFalse(main.heuristic(self.article("Klientens och patientens rättigheter", "Information om vård")))

    def test_reflex_hunt_currently_rejected(self):
        self.assertFalse(main.heuristic(self.article("Reflexjakt i Pixne", "Familjeäventyr med reflexbana")))

    def test_healthcare_title_passes(self):
        self.assertTrue(main.heuristic(self.article("Hälso- och sjukvårdstjänster")))

    def test_social_care_title_passes(self):
        self.assertTrue(main.heuristic(self.article("Socialvårdstjänster")))

    def test_keyword_in_title_scores_three(self):
        self.assertTrue(main.heuristic(self.article("Vaccination")))

    def test_one_keyword_in_body_is_insufficient(self):
        self.assertFalse(main.heuristic(self.article("Information", "vård")))

    def test_two_keywords_in_body_pass(self):
        self.assertTrue(main.heuristic(self.article("Information", "vård och hälsa")))

    def test_negative_keyword_can_cancel_title_match(self):
        self.assertFalse(main.heuristic(self.article("Vård upphandling")))

    def test_only_first_1800_body_characters_count(self):
        self.assertFalse(main.heuristic(self.article("Information", "x" * 1800 + " vård hälsa")))

    def test_repeated_keyword_counts_only_once(self):
        self.assertFalse(main.heuristic(self.article("Information", "vård vård vård")))

    def test_fpa_taxi_reference_candidate(self):
        article = self.article("FPA-taxi")

        self.assertTrue(
            main.is_reference_candidate(article)
        )

    def test_patient_rights_reference_candidate(self):
        article = self.article(
            "Klientens och patientens rättigheter"
        )

        self.assertTrue(
            main.is_reference_candidate(article)
        )

    def test_social_services_reference_candidate(self):
        article = self.article("Socialvårdstjänster")

        self.assertTrue(
            main.is_reference_candidate(article)
        )

    def test_health_services_reference_candidate(self):
        article = self.article(
            "Hälso- och sjukvårdstjänster"
        )

        self.assertTrue(
            main.is_reference_candidate(article)
        )

    def test_unrelated_article_not_reference(self):
        article = self.article("Lediga jobb")

        self.assertFalse(
            main.is_reference_candidate(article)
        )

    def test_reflex_hunt_not_reference(self):
        article = self.article("Reflexjakt i Pixne")

        self.assertFalse(
            main.is_reference_candidate(article)
        )

    def test_reference_title_case_insensitive(self):
        article = self.article("  FPA-TAXI  ")

        self.assertTrue(
            main.is_reference_candidate(article)
        )

    def test_missing_title_not_reference(self):
        self.assertFalse(
            main.is_reference_candidate({})
        )


if __name__ == "__main__":
    unittest.main()
