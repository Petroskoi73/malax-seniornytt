"""Permanent JSON-lagring för Seniornytt v4.

Den här modulen hanterar datafiler lokalt. GitHub Actions behöver senare
committa ändringarna till repositoryt för att de ska bli permanenta.
"""

import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
ARTICLES_FILE = DATA_DIR / "articles.json"
PENDING_FILE = DATA_DIR / "pending.json"


def load_json(path, default=None):
    """Läs en JSON-fil. Saknas den returneras en tom lista som standard."""
    path = Path(path)
    if not path.exists():
        return [] if default is None else default
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)  # Felaktig JSON ska ge fel, inte radera data.


def save_json(path, data):
    """Skriv JSON säkert: temporär fil först, sedan atomiskt filbyte."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=".seniornytt-", suffix=".tmp", delete=False
        ) as file:
            temp_name = file.name
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_name, path)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)


def load_articles():
    """Hämta redan godkända artiklar."""
    articles = load_json(ARTICLES_FILE)
    if not isinstance(articles, list):
        raise ValueError("articles.json måste innehålla en lista")
    return articles


def save_articles(articles):
    """Spara redan godkända artiklar."""
    if not isinstance(articles, list):
        raise TypeError("articles måste vara en lista")
    save_json(ARTICLES_FILE, articles)


def load_pending():
    """Hämta artiklar som väntar på AI-granskning."""
    pending = load_json(PENDING_FILE)
    if not isinstance(pending, list):
        raise ValueError("pending.json måste innehålla en lista")
    return pending


def save_pending(pending):
    """Spara artiklar som väntar på AI-granskning."""
    if not isinstance(pending, list):
        raise TypeError("pending måste vara en lista")
    save_json(PENDING_FILE, pending)
