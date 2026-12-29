"""Artikelkö för Seniornytt v4.

Kön lagras i data/pending.json. Den innehåller både väntande artiklar
(pending/retry) och avvisade artiklar (rejected) för att undvika dubbla AI-anrop.
Godkända artiklar sparas separat i data/articles.json.
"""

from datetime import datetime, timezone

from . import storage

VALID_STATES = {"pending", "retry", "rejected"}


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def enqueue(article):
    """Lägg en ny artikel i kön om dess id inte redan finns någonstans."""
    article_id = article.get("id")
    if not isinstance(article_id, str) or not article_id.strip():
        raise ValueError("Artikeln måste ha ett icke-tomt id")
    if not article.get("url") or not article.get("title"):
        raise ValueError("Artikeln måste ha url och title")

    queue = storage.load_pending()
    approved = storage.load_articles()
    if any(a.get("id") == article_id for a in queue + approved):
        return False

    queue.append({**article, "status": "pending", "attempts": 0,
                  "added_at": utc_now(), "last_error": None})
    storage.save_pending(queue)
    return True


def next_articles(limit=5):
    """Hämta högst limit artiklar som behöver AI, utan att ändra kön."""
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
        raise ValueError("limit måste vara ett heltal >= 0")
    return [a for a in storage.load_pending()
            if a.get("status") in ("pending", "retry")][:limit]


def record_failure(article_id, error):
    """Behåll artikeln för ett nytt försök vid nästa körning."""
    queue = storage.load_pending()
    for article in queue:
        if article.get("id") == article_id and article.get("status") in ("pending", "retry"):
            article["status"] = "retry"
            article["attempts"] = article.get("attempts", 0) + 1
            article["last_error"] = str(error)[:180]
            storage.save_pending(queue)
            return
    raise KeyError(f"Ingen väntande artikel med id {article_id}")


def record_verdict(article_id, relevant, bullets=None, category="Övrigt", event_date=None, event_end_date=None, date_confidence="uncertain", content_type="news"):
    """Spara AI-beslut. Godkänd artikel flyttas till articles.json."""
    if not isinstance(relevant, bool):
        raise TypeError("relevant måste vara True eller False")
    
    if content_type not in ("news", "reference", "irrelevant"):
        raise ValueError("Ogiltig content_type")
        
    queue = storage.load_pending()
    index = next((i for i, a in enumerate(queue)
                  if a.get("id") == article_id and a.get("status") in ("pending", "retry")), None)
    if index is None:
        raise KeyError(f"Ingen väntande artikel med id {article_id}")

    if relevant:
        if not isinstance(bullets, list) or not bullets or not all(isinstance(b, str) and b.strip() for b in bullets):
            raise ValueError("Godkänd artikel måste ha en lista med punkter")
            
        approved = storage.load_articles()
        article = dict(queue[index])
        article.pop("last_error", None)
        article["status"] = "approved"
        article["bullets"] = bullets
        article["summary"] = " ".join(bullets)
        article["category"] = category
        article["event_date"] = event_date
        article["event_end_date"] = event_end_date
        article["date_confidence"] = date_confidence
        article["content_type"] = content_type
        article["reviewed_at"] = utc_now()

        if not any(a.get("id") == article_id for a in approved):
            approved.append(article)
            storage.save_articles(approved)
        queue.pop(index)
    else:
        queue[index]["status"] = "rejected"
        queue[index]["reviewed_at"] = utc_now()
    storage.save_pending(queue)

