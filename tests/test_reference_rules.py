"""Tests written before implementing reference candidate rules in src.main.

Proposed contract:
- is_reference_candidate(article) identifies a small set of evergreen service pages.
- passes_candidate_filters(article, cutoff) allows those pages to bypass the
  age and general heuristic gates, but does not auto-approve their content.
"""
import unittest
from src.main import is_reference_candidate, passes_candidate_filters


class ReferenceRulesTests(unittest.TestCase):
    CUTOFF = "2026-09-21"

    @staticmethod
    def article(title, date=None, text="", url="https://example.org/page"):
        return {"title": title, "date": date, "text": text, "url": url}

    def test_fpa_taxi_is_reference_candidate(self):
        self.assertTrue(is_reference_candidate(self.article("FPA-taxi")))

    def test_patient_rights_is_reference_candidate(self):
        self.assertTrue(is_reference_candidate(self.article("Klientens och patientens rättigheter")))

    def test_old_social_services_is_reference_candidate(self):
        self.assertTrue(is_reference_candidate(self.article("Socialvårdstjänster", "2021-10-28")))

    def test_old_health_services_is_reference_candidate(self):
        self.assertTrue(is_reference_candidate(self.article("Hälso- och sjukvårdstjänster", "2021-09-29")))

    def test_unrelated_page_is_not_reference_candidate(self):
        self.assertFalse(is_reference_candidate(self.article("Lediga jobb")))

    def test_reflex_hunt_is_not_reference_candidate(self):
        self.assertFalse(is_reference_candidate(self.article("Reflexjakt i Pixne")))

    def test_old_reference_bypasses_age_gate(self):
        item = self.article("Socialvårdstjänster", "2021-10-28")
        self.assertTrue(passes_candidate_filters(item, self.CUTOFF))

    def test_undated_reference_bypasses_heuristic_gate(self):
        item = self.article("FPA-taxi", None, "Information om vårdtransport")
        self.assertTrue(passes_candidate_filters(item, self.CUTOFF))

    def test_old_nonreference_is_rejected(self):
        item = self.article("Gammalt kommunalt meddelande", "2021-10-28")
        self.assertFalse(passes_candidate_filters(item, self.CUTOFF))

    def test_new_irrelevant_page_is_rejected(self):
        item = self.article("Lediga jobb", "2026-12-20")
        self.assertFalse(passes_candidate_filters(item, self.CUTOFF))

    def test_new_relevant_news_still_passes(self):
        item = self.article("Vaccination för äldre", "2026-12-20")
        self.assertTrue(passes_candidate_filters(item, self.CUTOFF))


if __name__ == "__main__":
    unittest.main()
