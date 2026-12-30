"""Manuell, skrivskyddad klassificering av sex Seniornytt-artiklar.

Kör från projektroten: PYTHONPATH=. python tests/check_content_types.py
Gör högst sex Gemini-anrop, inga återförsök och inga dataändringar.
"""
import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from src.main import SENIORNYTT_SCHEMA

ROOT = Path(__file__).resolve().parents[1]
TITLES = (
    "Klient- och patientfakturering",
    "Alla tjänster under samma digitala tak",
    "Uträtta dina ärenden",
    "Servicenummer",
    "Ge respons",
    "Delta och påverka",
)
ALLOWED_HOSTS = {"osterbottensvalfard.fi", "www.osterbottensvalfard.fi",
                 "www.malax.fi", "malax.fi", "malaxforsamling.fi", "www.malaxforsamling.fi"}


def get_original_text(url, session):
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("Otillåten källadress")
    response = session.get(url, timeout=25)
    response.raise_for_status()
    if "text/html" not in response.headers.get("Content-Type", "text/html"):
        raise ValueError("Källan returnerade inte HTML")
    if len(response.content) > 3_000_000:
        raise ValueError("För stor HTML-sida")
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup.select("script,style,nav,footer,header,aside,form,button"):
        tag.decompose()
    area = soup.select_one("article,main,.entry-content,.content") or soup.body or soup
    return area.get_text(" ", strip=True)[:9500]


def classify(article, text, key, model, session):
    prompt = (
        "Du är redaktör för Seniornytt i Malax, för äldre invånare. "
        "Klassificera artikelns INNEHÅLL, inte bara rubriken. "
        "content_type: news = aktuell förändring eller kommande aktivitet med konkret nyhetsvärde; "
        "reference = varaktigt användbar serviceinformation utan aktuellt nyhetsvärde; "
        "irrelevant = saknar praktisk relevans. "
        "relevant är boolean, score 0-100, bullets 2-3 korta punkter om relevant annars tom lista, "
        "category är Vård och service, Aktiviteter eller Övrigt. "
        "event_date och event_end_date är YYYY-MM-DD eller null; "
        "date_confidence är confirmed, uncertain eller not_applicable. "
        "Hitta inte på årtal eller andra fakta. Returnera endast JSON enligt schemat.\n"
        f"Rubrik: {article['title']}\nKälla: {article.get('source')}\n"
        f"Publicerad: {article.get('date')}\nArtikeltext: {text}"
    )
    response = session.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        headers={"x-goog-api-key": key},
        json={"contents": [{"parts": [{"text": prompt}]}],
              "generationConfig": {"responseMimeType": "application/json",
                                   "responseSchema": SENIORNYTT_SCHEMA,
                                   "temperature": 0.1}},
        timeout=45,
    )
    if not response.ok:
        raise ValueError(f"Gemini HTTP {response.status_code}: {response.text[:250]}")
    obj = json.loads(response.json()["candidates"][0]["content"]["parts"][0]["text"])
    required = set(SENIORNYTT_SCHEMA["required"])
    if not isinstance(obj, dict) or set(obj) != required:
        raise ValueError("Fel antal eller namn på JSON-fält")
    if obj["content_type"] not in ("news", "reference", "irrelevant"):
        raise ValueError("Ogiltig content_type")
    if type(obj["relevant"]) is not bool or type(obj["score"]) is not int or not 0 <= obj["score"] <= 100:
        raise ValueError("Ogiltig relevans eller poäng")
    if obj["content_type"] == "irrelevant" and obj["relevant"]:
        raise ValueError("irrelevant får inte vara relevant=true")
    return obj


def main():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    model = os.environ.get("GEMINI_MODEL", "").strip()
    if not key or not model:
        raise SystemExit("GEMINI_API_KEY och GEMINI_MODEL måste vara satta")
    articles = json.loads((ROOT / "data" / "articles.json").read_text(encoding="utf-8"))
    by_title = {a.get("title", "").strip().casefold(): a for a in articles}
    session = requests.Session()
    session.headers.update({"User-Agent": "MalaxSeniornytt/1.0 (manual read-only classification test)"})
    calls = 0
    failures = 0
    for title in TITLES:
        article = by_title.get(title.casefold())
        if not article:
            print(f"SAKNAS i articles.json: {title}")
            continue
        try:
            text = get_original_text(article["url"], session)
            if len(text) < 100:
                raise ValueError("För kort originaltext")
            if calls:
                time.sleep(30)
            calls += 1
            result = classify(article, text, key, model, session)
            print(f"{title} | {result['content_type']} | relevant={result['relevant']} | score={result['score']}", flush=True)
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            failures += 1
            print(f"FEL: {title}: {exc}", file=sys.stderr, flush=True)
    print(f"Gemini-anrop: {calls}; fel: {failures}; ingen data sparad")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
