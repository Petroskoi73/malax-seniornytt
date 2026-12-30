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


if __name__ == "__main__":
    unittest.main()
