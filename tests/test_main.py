import unittest
from src.main import normalize, heuristic, render, SITE

class TestSeniornytt(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize('https://example.com/a/#x'), 'https://example.com/a')
    def test_relevance(self):
        self.assertTrue(heuristic({'title':'Seniorträff för äldre', 'text':'Välkommen till en trevlig träff för seniorer.'}))
        self.assertFalse(heuristic({'title':'Kommunal upphandling', 'text':'Ett protokoll om bygglov.'}))
    def test_render(self):
        article = {
            'id': 'a',
            'url': 'https://example.com/a',
            'title': 'Seniorträff',
            'source': 'Test',
            'summary': 'Välkommen',
            'date': '2026-12-20',
            'first_seen': '2026-12-20',
            'category': 'Aktiviteter',
            'event_date': '2099-01-15',
            'event_end_date': '2099-01-15',
            'date_confidence': 'confirmed'
        }

        render([article], '2026-12-21')

        page = SITE.read_text(encoding='utf-8')

        self.assertIn('Seniorträff', page)
        self.assertIn('Originalartikel', page)

if __name__=='__main__': unittest.main()
