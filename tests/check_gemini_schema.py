"""Manuellt Gemini-schematest. Körs inte av unittest discover."""
import json
import os
import sys

import requests
from src.main import SENIORNYTT_SCHEMA


def main():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    model = os.environ.get("GEMINI_MODEL", "").strip()
    if not key or not model:
        raise SystemExit("GEMINI_API_KEY och GEMINI_MODEL måste vara satta.")

    # Testtext, inte en nyhetskälla. Ingen artikelhämtning eller datalagring.
    prompt = (
        "Du är redaktör för Seniornytt i Malax. Bedöm följande text för äldre "
        "invånare i Malax. Returnera endast JSON enligt schemat. "
        "relevant är boolean; score är heltal 0-100; category är exakt "
        "Vård och service, Aktiviteter eller Övrigt; bullets är 2-3 korta "
        "svenska punkter om relevant, annars []; event_date är YYYY-MM-DD "
        "eller null. Hitta inte på datum eller uppgifter.\n"
        "Rubrik: Jul i Malax 2026\n"
        "Källa: Malax kommun\n"
        "Publicerad: 2026-12-16\n"
        "Artikel: Under jullovet ordnas reflexjakt i Pixne, Petalax och "
        "Bergö den 23 december till 6 januari. Årtalet för slutdagen "
        "framgår inte uttryckligen av evenemangstexten."
    )
    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + model + ":generateContent"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": SENIORNYTT_SCHEMA,
            "temperature": 0.1,
        },
    }
    # Exakt ett HTTP-anrop. Ingen retry och ingen ändring av JSON-filer.
    response = requests.post(
        endpoint,
        headers={"x-goog-api-key": key},
        json=payload,
        timeout=45,
    )
    if not response.ok:
        # Visa status och begränsad feltext, aldrig nyckel eller headers.
        print(f"Gemini HTTP {response.status_code}: {response.text[:600]}", file=sys.stderr)
        raise SystemExit(1)

    try:
        raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        obj = json.loads(raw)
        required = set(SENIORNYTT_SCHEMA["required"])
        assert isinstance(obj, dict) and set(obj) == required
        assert type(obj["relevant"]) is bool
        assert type(obj["score"]) is int and 0 <= obj["score"] <= 100
        assert obj["category"] in ("Vård och service", "Aktiviteter", "Övrigt")
        assert isinstance(obj["bullets"], list) and len(obj["bullets"]) <= 3
        assert all(isinstance(b, str) for b in obj["bullets"])
        if obj["relevant"]:
            assert 2 <= len(obj["bullets"]) <= 3
            assert all(b.strip() and len(b.split()) <= 20 for b in obj["bullets"])
            assert sum(len(b.split()) for b in obj["bullets"]) <= 55
        else:
            assert not obj["bullets"]
        assert obj["event_date"] is None or (
            isinstance(obj["event_date"], str)
            and __import__("re").fullmatch(r"\d{4}-\d{2}-\d{2}", obj["event_date"])
        )
    except (KeyError, IndexError, ValueError, TypeError, AssertionError) as exc:
        print(f"Gemini-schema: FEL ({type(exc).__name__})", file=sys.stderr)
        raise SystemExit(1)

    print("Gemini-schema: OK")
    print("Beslut:", "approved" if obj["relevant"] and obj["score"] >= 75 else "rejected")
    print("Poäng:", obj["score"])
    print("Kategori:", obj["category"])
    print("Punkter:", len(obj["bullets"]))
    print("Evenemangsdatum:", obj["event_date"])


if __name__ == "__main__":
    main()
