"""Read-only diagnostic of Seniornytt v4 candidate filtering.
Run from repository root: python -m tests.check_rejected_articles
Or: python tests/check_rejected_articles.py
"""
import hashlib
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import main

def explain_heuristic(article):
    """Beräkna poäng och visa vilka sökord som matchar."""

    title = article["title"].lower()
    text = (
        article["title"] + " " + article["text"][:1800]
    ).lower()

    positive = [
        (word, 3 if word in title else 1)
        for word in main.KEYWORDS
        if word in text
    ]

    negative = [
        (word, -2)
        for word in main.NEGATIVE
        if word in text
    ]

    score = sum(
        points for _, points in positive + negative
    )

    return score, positive, negative


def print_scoring(article):
    """Skriv ut poängsättningen för en artikel."""

    score, positive, negative = explain_heuristic(article)

    print("  Positiva träffar:")

    for word, points in positive:
        print(f"    {word}: +{points}")

    if not positive:
        print("    Inga")

    print("  Negativa träffar:")

    for word, points in negative:
        print(f"    {word}: {points}")

    if not negative:
        print("    Inga")

    print(f"  Slutpoäng: {score}")
    print(f"  Beslut: {'GODKÄND' if score >= 2 else 'AVVISAD'}")

    if main.heuristic(article) != (score >= 2):
        print("  VARNING: Diagnostiken skiljer sig från heuristic()")

def audit():
    cutoff = (datetime.now(timezone.utc).date() - timedelta(days=100)).isoformat()
    known = {
        a.get("id")
        for a in main.storage.load_articles() + main.storage.load_pending()
    }
    counts = {"candidates": 0, "known": 0, "too_old": 0,
              "heuristic_rejected": 0, "would_queue": 0,
              "no_extract": 0, "errors": 0}
    print("Seniornytt v4: read-only filter audit")
    print(f"Date cutoff: {cutoff} (100 days)")
    print("No Gemini calls, queue writes or article writes.\n")
    for source in main.CONFIG["sources"]:
        try:
            entries = main.candidates(source)
            for url, title in entries:
                counts["candidates"] += 1
                uid = hashlib.sha256(main.normalize(url).encode()).hexdigest()[:20]
                if uid in known:
                    counts["known"] += 1
                    continue
                try:
                    article = main.extract(url, title, source)
                    if not article:
                        counts["no_extract"] += 1
                        print(f"[NO EXTRACTION] {title} | {url}")
                        continue
                    date = article.get("date")
                    if date and date < cutoff:
                        reason = "TOO OLD"
                        counts["too_old"] += 1
                    elif not main.heuristic(article):
                        reason = "HEURISTIC REJECTED"
                        counts["heuristic_rejected"] += 1
                    else:
                        counts["would_queue"] += 1
                        continue
                    print(f"[{reason}] {article.get('title', title)}")
                    print(f"  Date: {date or 'missing'}")
                    print(f"  URL: {url}")
                    print(f"  Source: {article.get('source', source)}")
                    print_scoring(article)
                    print()
                except Exception as exc:
                    counts["errors"] += 1
                    print(f"[ERROR] {title} | {url} | {exc}")
        except Exception as exc:
            counts["errors"] += 1
            print(f"[SOURCE ERROR] {source}: {exc}")
    print("\nSUMMARY")
    for name, value in counts.items():
        print(f"{name}: {value}")
    print("Note: HEURISTIC REJECTED identifies the function result, not its internal rule.")


if __name__ == "__main__":
    audit()
