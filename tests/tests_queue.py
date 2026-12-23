import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src import queue, storage


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        p1 = patch.object(storage, "PENDING_FILE", root / "pending.json")
        p2 = patch.object(storage, "ARTICLES_FILE", root / "articles.json")
        p1.start(); p2.start()
        self.addCleanup(p1.stop); self.addCleanup(p2.stop)
        self.item = {"id": "abc", "url": "https://example.org/a", "title": "Seniorträff", "source": "Malax"}

    def test_deduplication(self):
        self.assertTrue(queue.enqueue(self.item))
        self.assertFalse(queue.enqueue(self.item))
        self.assertEqual(len(queue.next_articles()), 1)

    def test_retry_preserves_article(self):
        queue.enqueue(self.item)
        queue.record_failure("abc", "503 Service Unavailable")
        self.assertEqual(queue.next_articles()[0]["attempts"], 1)
        self.assertEqual(queue.next_articles()[0]["status"], "retry")

    def test_approve_moves_to_articles(self):
        queue.enqueue(self.item)
        queue.record_verdict("abc", True, ["Träff för seniorer.", "Ingen anmälan krävs."], "Aktiviteter")
        self.assertEqual(queue.next_articles(), [])
        self.assertEqual(storage.load_articles()[0]["status"], "approved")
        self.assertFalse(queue.enqueue(self.item))

    def test_rejected_not_queued_again(self):
        queue.enqueue(self.item)
        queue.record_verdict("abc", False)
        self.assertEqual(queue.next_articles(), [])
        self.assertFalse(queue.enqueue(self.item))

    def test_limit(self):
        for n in range(8):
            queue.enqueue({**self.item, "id": str(n)})
        self.assertEqual(len(queue.next_articles(5)), 5)


if __name__ == "__main__":
    unittest.main()
