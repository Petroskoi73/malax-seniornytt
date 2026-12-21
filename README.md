# 🌿 Seniornytt i Malax

En liten, svenskspråkig nyhetssida för seniorer i Malax. Hämtar nyheter från Malax kommun, Österbottens välfärdsområde och Malax församling, sammanfattar nya relevanta artiklar med Gemini AI och publicerar en statisk webbplats via GitHub Pages. Ingen dator behöver vara påslagen hemma.

## Kom igång på GitHub

1. Skapa ett **publikt** GitHub-repository, t.ex. `malax-seniornytt`. Ladda upp **hela projektets innehåll**, inklusive `.github/workflows/weekly.yml` (dolda mappar måste följa med).
2. Gå till **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. Skaffa en API-nyckel i [Google AI Studio](https://aistudio.google.com/api-keys). Kontrollera att ditt konto har en modell med tillgänglig gratisnivå. Gå till **Settings → Secrets and variables → Actions → New repository secret** och lägg till `GEMINI_API_KEY`.
4. Om standardmodellen inte är tillgänglig på ditt konto, skapa en **repository variable** `GEMINI_MODEL` med ett modell-ID som är tillgängligt för din nyckel.
5. Öppna **Actions → Uppdatera Seniornytt → Run workflow** för första körningen. Vänta på grön status.
6. Öppna `https://DITT-NAMN.github.io/malax-seniornytt/` och bokmärk adressen på mammas dator. Denna URL är ett exempel: byt namn och repository efter ditt GitHub-konto.

**Schemat:** varje måndag 05:17 UTC (07:17 vintertid i Finland, 08:17 sommartid). GitHub kan fördröja schemalagda körningar och kan inaktivera scheman efter längre tids inaktivitet. Kontrollera Actions ibland.

## Köra lokalt (valfritt)

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
# sätt GEMINI_API_KEY i miljön, inte i kodfiler
python -m src.main
python -m unittest discover -s tests
```

Öppna `docs/index.html` i webbläsaren. Utan API-nyckel används en enkel textsammanfattning och nyckelordsfiltrering. Publicering sker inte automatiskt från en lokal körning.

## Administrera

- **Ändra källor:** `sources.json`.
- **Ändra sökord och relevans:** `src/main.py`, listan `KEYWORDS` och funktionen `heuristic`.
- **Uppdatera direkt:** GitHub → Actions → Run workflow.
- **Kontrollera fel:** GitHub → Actions → senaste körning → loggar.
- **Ta bort en artikel:** historiken sparas i GitHub Actions-cache, inte i repot. För enkel manuell borttagning krävs en framtida blocklista. Ändra inte cache manuellt.
- **Inga API-nycklar i repot.** GitHub Pages är offentligt, inklusive länkar och sammanfattningar.

## Viktiga begränsningar

- Källornas HTML-struktur kan ändras; då måste selektorer och länkmönster justeras.
- Vissa artiklar/evenemang kan missas. Församlingens kalender kan behöva en särskild kalenderadapter för fullständig täckning.
- Nyhetslistor utan fullständig artikeltext eller datum kan missas. Den första körningen hämtar bara artiklar med publiceringsdatum inom cirka 100 dagar (eller artiklar utan säkert datum).
- AI får endast offentlig artikeltext. Sammanfattningar är **inte officiell medicinsk rådgivning**. Originalkällan gäller.
- GitHub Actions-cache används som enkel beständig lagring mellan körningar. Den är inte en databas och kan rensas/utgå. Vid rensning kan tidigare artiklar återupptäckas. För långsiktig stabilitet rekommenderas en separat datalagring eller att historiken versionshanteras i en dedikerad branch.
- Gratis API-kvoter och modell-ID kan ändras. Vid API-fel visas en enklare sammanfattning.
- Respektera källornas användarvillkor, robots-regler och rimliga anropsintervall. Detta är en personlig informationssammanställning, inte en officiell tjänst.

## Struktur

- `src/main.py`: insamling, relevans, AI, deduplicering, HTML-generering.
- `sources.json`: källor och URL-mönster.
- `.github/workflows/weekly.yml`: veckovis molnkörning och publicering.
- `docs/index.html`: genereras automatiskt.
- `data/articles.json`: sparas mellan körningar i GitHub-cache.
- `tests/`: grundläggande tester.

## Utvecklingsidéer

1. Kalenderstöd för kommande aktiviteter, inklusive återkommande träffar.
2. Separat blocklista och adminfunktion för att dölja enskilda artiklar.
3. Larm vid fel via GitHubs Actions-notiser till ditt konto.
4. Starkare datumtolkning och regelbunden omkontroll av ändrade artiklar.
