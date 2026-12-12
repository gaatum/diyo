# Build plan

Working name: **WallFind** (rename freely). A web app that turns phone photos of
paper lists posted on walls after a disaster (hospital, police, army camp,
morgue lists) into checked, searchable records, and lets a family keep a
private standing search that alerts them when a newly scanned list holds a
possible match, without exposing the lists themselves.

Deadline: Sun 13 Dec 2026, 1:00 PM ET. Demo video max 2 minutes: one scan,
one alert, the privacy gate.

## 1. Stack (final)

| Layer | Choice | Why |
|---|---|---|
| Server | Python 3.12, FastAPI, Uvicorn | one process, fast to write, easy to host |
| Storage | SQLite file (`data/wallfind.db`), photos in `data/uploads/` | zero setup; demo data reseeds on start |
| Extraction | Vision model through the official `anthropic` Python SDK, model from env `SCAN_MODEL` (default `claude-opus-5-5`), structured JSON output | best measured accuracy in our test (see `eval/RESULTS.md`) |
| Fallback | Tesseract 5 (`nep`, `hin`, `tam`, `tel`, `eng`) when no API key | works offline; poor accuracy, shown as such |
| Matching | `indic-transliteration` + `rapidfuzz`, own sound-key rules (`app/match.py`) | cross-script Devanagari / Tamil / Telugu / Latin |
| Front end | Plain HTML + vanilla JS + one CSS file, no build step | mobile first, nothing to compile |
| Deploy | One Dockerfile; runs on Render or Hugging Face Spaces (port from `$PORT`, default 7860) | free hosting, judges can open a link |

Environment variables: `ANTHROPIC_API_KEY` (optional), `SCAN_MODEL`,
`VOLUNTEER_CODE` (default `demo`), `DEMO_MODE` (default `1`: seed sample
postings on start), `PORT`.

## 2. Repository layout and owners

Each module owns its files. Nobody edits a file they do not own; ask the
owner (or the integrator) instead. Shared contracts are in section 3.

| Module | Files owned | Owner | Core/stretch | Depends on |
|---|---|---|---|---|
| M0 Integration: DB, API routes, privacy gate, alerts | `app/main.py`, `app/db.py`, `app/gate.py`, `tests/test_api.py` | integrator | core | contracts only |
| M1 Matcher + "why matched" | `app/match.py`, `tests/test_match.py` | integrator | core | none |
| M2 Extraction | `app/extract.py`, `tests/test_extract.py`, `eval/run_vision.py` | worker A | core | contract 3.1 |
| M3 Volunteer UI (scan + check every row) | `app/static/scan.html`, `app/static/scan.js` | worker B | core | contract 3.2 |
| M4 Family UI (search, gate, saved search, alerts) | `app/static/index.html`, `app/static/search.js`, `app/static/watch.html`, `app/static/watch.js` | worker C | core | contract 3.2 |
| M5 Shared look | `app/static/style.css`, `app/static/about.html` | worker C | core | none |
| M6 Demo data + deploy | `seed/` (images, `postings.json`), `app/seed.py`, `Dockerfile`, `requirements.txt`, `.dockerignore`, `render.yaml` | worker D | core | contract 3.3 |
| M7 Eval + README + limits | `eval/` (except `run_vision.py`), `README.md`, `eval/RESULTS.md` | integrator | core | M2 for live numbers |
| M8 PFIF export | `app/pfif.py` | any worker once free | stretch | M0 |
| M9 Offline capture (queue photos, extract on reconnect) | `app/static/offline.js` | any | stretch | M3 |

Workers B, C and D can start at once against the contracts. Worker A can
start at once. The integrator wires everything and runs the acceptance tests.

How to share code between workers: work on a branch named after your
module (`m3-scan-ui`), commit often with plain descriptive messages, and
push the branch. The integrator merges to `main`. Use only made-up people
in all data.

## 3. Contracts

### 3.1 Extraction (M2)

```python
# app/extract.py
def extract_rows(image_bytes: bytes, hint_script: str | None = None) -> dict
```

Returns:

```json
{
  "engine": "vision" | "tesseract" | "cache",
  "model": "claude-opus-5-5" | null,
  "image_w": 1600, "image_h": 1200,
  "title": "शिक्षण अस्पताल, महाराजगंज — घाइतेहरूको सूची",
  "list_date": "२०८३/०५/१३" | null,
  "rows": [
    {"row_no": "1", "name": "मीना अधिकारी", "age": "२७", "sex": "म",
     "place": "कास्की, पोखरा-१२", "note": "",
     "box": [x0, y0, x1, y1],            // pixels in the original image, or null
     "unclear": ["age"]}                 // fields the engine was unsure of
  ],
  "warnings": ["no API key: used Tesseract, expect many errors"]
}
```

* Vision path: resize so the long edge is at most 2576 px and visual tokens at
  most 4784 (`ceil(w/28)*ceil(h/28)`), send as base64 image, ask for pixel
  boxes on the resized image, scale boxes back to the original. Use
  `client.beta.messages.create(model=SCAN_MODEL, max_tokens=16000,
  betas=["server-side-fallback-2026-07-01"], fallbacks="default",
  output_config={"effort": "medium", "format": {"type": "json_schema", ...}})`.
  Check `stop_reason == "refusal"` before reading content. Copy text exactly as
  written, in its original script; never translate or "fix" names; mark
  unclear fields instead of guessing.
* Cache path: if `sha256(image_bytes)` is a key in `seed/postings.json`
  (`"extraction"` field), return that, engine `cache`. This is what demo mode
  and judges without a key use.
* Tesseract path: `tesseract - - -l nep+eng --psm 4` (pick langs by
  `hint_script`), one row per non-empty line, whole line in `name`, other
  fields empty, `box` from `--psm 4 tsv` line boxes if easy, else null.
* Errors: raise `ExtractError(message)` with a message a volunteer can read.

Acceptance (M2): `pytest tests/test_extract.py` passes offline (cache path +
Tesseract path on `seed/` images); `python eval/run_vision.py
/path/truth.json /path/img` writes rows JSON in the format `eval/score.py`
reads and, with a key, scores on the 14 synthetic lists in `eval/samples/`.

### 3.2 HTTP API (M0, used by M3 and M4)

All JSON. Volunteer endpoints need header `X-Volunteer-Code`.

| Method, path | Body / query | Response |
|---|---|---|
| `POST /api/scan` (volunteer) | multipart: `photo` (file), `site`, `list_type` (`injured`/`rescued`/`sheltered`/`missing`/`dead`/`unidentified`), `photo_date` (YYYY-MM-DD), `hint_script` (optional) | `{"posting_id": 12, "extraction": <3.1 dict>, "photo_url": "/api/postings/12/photo"}` posting status `draft` |
| `GET /api/postings/{id}/photo` (volunteer) | | JPEG |
| `GET /api/postings/{id}/rowcrop/{i}` (volunteer) | | JPEG crop of row i box (padded), or 404 if no box |
| `POST /api/postings/{id}/publish` (volunteer) | `{"rows": [{"row_no","name","age","sex","place","note","box","checked": true}]}` | `{"published": 12, "records": 11, "alerts_created": 2}`; 400 if any row has `checked != true`. Deleted rows are simply left out. |
| `POST /api/search` | `{"name": "...", "age": "34", "sex": "F", "place": "Rasuwa"}` name + at least one other field required | `{"matches": [Match]}` |
| `POST /api/watch` | same body as search, plus optional `contact` | `{"token": "w_8f3...", "watch_url": "/watch.html#w_8f3..."}` |
| `GET /api/watch/{token}` | | `{"search": {...}, "created_at", "alerts": [Match + "found_at", "seen"]}` |
| `POST /api/match/{match_id}/check` | `{"answer": "..."}` | `{"ok": true, "reveal": Reveal}` or `{"ok": false, "tries_left": 2}` |
| `GET /api/match/{match_id}/crop` | query `k=<reveal key>` | JPEG crop of that one row only |
| `GET /api/stats` | | `{"postings": 9, "records": 104, "sites": 6}` (counts only, no names) |

`Match` (what a searcher sees before the check; reveals nothing they did not type):

```json
{"match_id": "m_51c...", "confidence": 0.86, "band": "strong",
 "why": [{"field": "name", "score": 0.97, "text": "name sounds very similar to what you typed (97%)", "notes": ["compared across scripts (Latin to Devanagari)"]},
         {"field": "age", "score": 1.0, "text": "age is close to what you gave", "notes": []}],
 "minor": false,
 "check_question": "What is their home village or ward?",
 "list_kind": "a list of people being treated"}
```

`list_kind` is a gentle phrase per `list_type`; for `dead`/`unidentified` it is
"a list posted at a morgue or about people not yet identified". The tool never
says a person is dead.

`Reveal` (only after a correct check answer):

```json
{"site": "Teaching Hospital, Maharajgunj", "list_type": "injured",
 "photo_date": "2026-08-29", "listed_name": "मीना अधिकारी",
 "crop_url": "/api/match/m_51c.../crop?k=...",
 "next_step": "Ask at the ward desk of Teaching Hospital, Maharajgunj and show this list photo from 29 Aug 2026. This is a possible match, not a confirmation."}
```

Privacy rules (enforced in M0, `app/gate.py`):
1. No endpoint lists records or postings to the public. No bulk export.
2. Search needs a name plus at least one more detail.
3. Check question asks for a field the searcher did not give (place first,
   then age, then sex); a correct answer is fuzzy place similarity >= 0.75 or
   age within 5. Three wrong answers lock that match for that searcher.
4. Records with age under 18 never reveal; `minor: true`, and the reveal step
   is replaced by: "This may be a child. For their safety, details are shared
   only through the Red Cross or police desk. Give them reference <code>."
5. Crops show one row only, never the whole sheet.

### 3.3 Demo data (M6)

`seed/postings.json`: list of postings, each

```json
{"file": "seed/img/teaching_hospital_ward4.jpg", "sha256": "...",
 "site": "Teaching Hospital, Maharajgunj", "list_type": "injured",
 "photo_date": "2026-08-29", "publish": true,
 "extraction": <3.1 dict with engine "cache">}
```

At least 8 postings, around 100 rows, Devanagari, Latin, Tamil, Telugu; all
people invented. Two postings have `"publish": false`: they are the live demo
scans (the volunteer uploads one during the video and it triggers an alert for
a saved search seeded in `seed/watches.json`). Images come from
`eval/make_lists.py` (extend it to write row boxes). Row boxes must be
correct for the demo images.

Acceptance (M6): `docker build .` succeeds; `docker run -p 7860:7860` serves
the app with demo data and no API key; `render.yaml` deploys the same image.

## 4. UI flows (M3, M4, M5)

Mobile first, large tap targets, works at 360 px wide, plain English.
Every page has a banner: "Demo. Every person and list here is made up."

* **Volunteer scan (`scan.html`)**: enter volunteer code once (kept in
  localStorage) -> take or choose photo (`<input type=file accept=image/*
  capture=environment>`) -> site, list type, date -> "Read list" -> spinner
  -> rows as cards: row crop image above editable fields; unclear fields
  highlighted; a "Checked against photo" toggle per row; delete row; add row
  -> "Publish" enabled only when every remaining row is checked -> shows how
  many alerts fired.
* **Family search (`index.html`)**: name (any script), age, sex, home area ->
  results: list of possible matches with confidence band and "why" lines, no
  site, no list name -> each match has "Check and see where" (asks the check
  question) -> reveal card with row crop, site, date, next step. Below the
  results: "Keep watching for new lists" -> creates a watch and shows the
  private link to save.
* **Watch page (`watch.html#token`)**: the saved search, polls
  `GET /api/watch/{token}` every 15 s, shows new alerts with a badge and a
  browser notification if allowed; each alert goes through the same check.
* **About (`about.html`)**: the problem in 5 lines, how it works, the limits,
  data sources, "all names are invented".

## 5. Acceptance tests (integrator runs before handover)

1. `pytest` green offline (match, extract cache path, API).
2. Cross-script: searching "Shrestha" finds "श्रेष्ठ"; "Murugan" finds
   "க. முருகன்"; "Lakshmi Reddy" finds "లక్ష్మి రెడ్డి"; "Ram Tamang" does not
   return "राम थापा" as strong.
3. Privacy: search response contains no site, no listed name, no photo URL;
   crop endpoint 403 without the reveal key; minors never reveal; 3 wrong
   answers lock.
4. Publish refuses unchecked rows.
5. Alert: create watch -> publish a demo posting containing that person ->
   `GET /api/watch/{token}` shows one alert within one request.
6. Demo walk-through under 2 minutes on a phone-size window.
7. Docker image runs with no key.

## 6. Out of scope (say so in README)

SMS, face matching, accounts, real deployment, real data, Chinese and Tibetan
transliteration, translation of the UI.
