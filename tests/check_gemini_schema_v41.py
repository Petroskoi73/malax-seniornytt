"""Manuellt integrationstest av Geminis sju fält. Ingen datalagring."""
import json
import os
import sys
from datetime import date

import requests
from src.main import SENIORNYTT_SCHEMA

FIELDS = {"relevant", "score", "bullets", "category", "content_type", "event_date", "event_end_date", "date_confidence"}
CATEGORIES = {"Vård och service", "Aktiviteter", "Övrigt"}
CONTENT_TYPES = {"news", "reference", "irrelevant"}
CONFIDENCE = {"confirmed", "uncertain", "not_applicable"}


def parse_date(value, field):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{field} måste vara sträng eller null")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field} är inte ett giltigt YYYY-MM-DD-datum") from exc
    if parsed.isoformat() != value:
        raise ValueError(f"{field} måste vara YYYY-MM-DD")
    return parsed


def validate(obj):
    if not isinstance(obj, dict) or set(obj) != FIELDS:
        raise ValueError("Fel eller saknade JSON-fält")
    if type(obj["relevant"]) is not bool:
        raise ValueError("relevant måste vara boolean")
    if type(obj["score"]) is not int or not 0 <= obj["score"] <= 100:
        raise ValueError("score måste vara heltal 0-100")
    if obj["category"] not in CATEGORIES:
        raise ValueError("Ogiltig category")
    bullets = obj["bullets"]
    if not isinstance(bullets, list) or not all(isinstance(x, str) for x in bullets):
        raise ValueError("bullets måste vara lista med strängar")
    if obj["relevant"]:
        if not 2 <= len(bullets) <= 3:
            raise ValueError("Godkänd artikel måste ha 2-3 punkter")
        if any(not x.strip() or len(x.split()) > 20 for x in bullets):
            raise ValueError("Tom eller för lång punkt")
        if sum(len(x.split()) for x in bullets) > 55:
            raise ValueError("Sammanfattningen är för lång")
    elif bullets:
        raise ValueError("Avvisad artikel ska ha tom punktlista")
    if obj["date_confidence"] not in CONFIDENCE:
        raise ValueError("Ogiltig date_confidence")
    start = parse_date(obj["event_date"], "event_date")
    end = parse_date(obj["event_end_date"], "event_end_date")
    if start and end and end < start:
        raise ValueError("Slutdatum ligger före startdatum")
    if obj["date_confidence"] == "not_applicable" and (start or end):
        raise ValueError("not_applicable kräver null för båda datumen")
    if obj["content_type"] not in CONTENT_TYPES:
        raise ValueError("Ogiltig content_type")
    if (
        obj["content_type"] == "irrelevant"
        and obj["relevant"]
    ):
        raise ValueError(
            "Irrelevant innehåll får inte godkännas"
        )

def main():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "").strip()
    if not key or not model:
        raise SystemExit("Saknar GEMINI_API_KEY eller GEMINI_MODEL")
    prompt = (
        "Du är redaktör för Seniornytt i Malax. Bedöm praktisk nytta för äldre. "
        "Returnera endast JSON enligt schemat. relevant är boolean, score 0-100, "
        "bullets 2-3 korta punkter om relevant annars [], category en av "
        "Vård och service/Aktiviteter/Övrigt. event_date är startdatum och "
        "event_end_date slutdatum (YYYY-MM-DD eller null). date_confidence är "
        "confirmed, uncertain eller not_applicable. Hitta inte på årtal. "
        "Blanda inte datum från olika evenemang.\n"
        "Rubrik: Jul i Malax 2026\nKälla: Malax kommun\n"
        "Publicerad: 2026-12-16\n"
        "Artikel: Reflexjakt ordnas i Pixne, Petalax och Bergö 23.12-6.1. "
        "Evenemangstexten anger inget årtal för slutdagen."
        "content_type ska vara news för aktuella nyheter, "
        "reference för varaktigt användbar information "
        "eller irrelevant för innehåll utan praktisk nytta. "
        "En informationssida är inte automatiskt en nyhet. "
    )
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": SENIORNYTT_SCHEMA,
            "temperature": 0.1,
        },
    }
    # Ett enda anrop, utan återförsök och utan att spara något.
    try:
        response = requests.post(endpoint, headers={"x-goog-api-key": key}, json=payload, timeout=45)
        if not response.ok:
            print(f"Gemini HTTP {response.status_code}: {response.text[:500]}", file=sys.stderr)
            raise SystemExit(1)
        raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        obj = json.loads(raw)
        validate(obj)
    except (requests.RequestException, KeyError, IndexError, ValueError, TypeError) as exc:
        print(f"Gemini-schema: FEL - {exc}", file=sys.stderr)
        raise SystemExit(1)
    print("Gemini-schema: OK (7 fält)")
    print("Beslut:", "approved" if obj["relevant"] and obj["score"] >= 75 else "rejected")
    print("Poäng:", obj["score"])
    print("Kategori:", obj["category"])
    print("Punkter:", len(obj["bullets"]))
    print("Startdatum:", obj["event_date"])
    print("Slutdatum:", obj["event_end_date"])
    print("Datumsäkerhet:", obj["date_confidence"])
    print("Innehållstyp:", obj["contente_type"])

if __name__ == "__main__":
    main()
