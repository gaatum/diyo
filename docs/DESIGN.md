# Diyo: technical design

Diyo turns phone photos of paper lists posted after a disaster (hospital,
army camp, relief camp, morgue and ward-office lists) into checked,
searchable records. A family can run a private search, or keep one running,
and is told when a newly scanned list holds a possible match, without the
lists themselves ever being exposed.

This document describes how the app works. For why it exists see
[IMPORTANCE.md](IMPORTANCE.md); for what it cannot do see
[LIMITATIONS.md](LIMITATIONS.md).

## Scope and status

This section is the agreed definition of what Diyo is. Anyone changing the
code should check their change against it first.

### What Diyo is

A web app that turns phone photos of paper lists posted after a disaster
into checked, searchable records, and lets a family search those records
across scripts, or keep a search running, without the lists themselves
ever being exposed. The demo is set after the 26 Aug 2026 Bhotekoshi flood in
Rasuwa, Nepal, and uses only made-up people.

### What Diyo is not

* Not a registry of the missing or the dead, and not an official tracing
  service. It never says a person is alive or dead.
* Not a place to browse lists. There is no list view and no export.
* Not a replacement for the Red Cross, the police or other tracing services;
  it points families to them.

### Built and working now

| Feature | Where |
|---|---|
| Volunteer scan: photo upload with site, list type and date | `scan.html`, `POST /api/scan` |
| Reading rows from the photo: demo cache, vision model, Tesseract fallback | `app/extract.py` |
| Row-by-row check against the photo; publish refused until every row is ticked | `scan.html`, `POST /api/postings/{id}/publish` |
| Search by name in Nepali, Tamil, Telugu or English, plus one more detail | `search.html`, `POST /api/search`, `app/match.py` |
| "Why this matched" lines in terms of what the family typed | `app/match.py` |
| Privacy gate: a check question before any reveal, three tries, one-row crop only | `app/gate.py` |
| Children's records never revealed; a reference code for the Red Cross or police desk instead | `app/gate.py` |
| Saved searches with alerts when a newly published list holds a possible match | `watch.html`, `POST /api/watch` |
| Made-up demo data (8 list images, 2 saved searches) loaded on start | `seed/`, `app/seed.py` |
| Tests, photo-reading test and matching test | `tests/`, `eval/` |
| Docker image and Render configuration | `Dockerfile`, `render.yaml` |

### Out of scope, on purpose

* Photos of people or face matching.
* User accounts and logins for families.
* Scraping or importing lists from websites, social media or news.
* DNA, fingerprints or any biometric data.
* Real people's data of any kind.
* SMS or email alerts, and a translated interface.

### Remaining before the deadline

1. Done: deployed on Render (https://diyo.onrender.com) and the demo flow
   checked on the live site.
2. Done: live-demo link in the README.
3. Done in part: reading tested on public handwriting datasets (Nepali,
   Hindi, Tamil, English, Chinese, printed Telugu, Tibetan), results in
   [LIMITATIONS.md](LIMITATIONS.md). Still to do: real handwritten name
   lists, Telugu handwriting, and a run through the app's own pipeline.
4. Done in part: false alarms for people on no list cut from 16 of 20 to 8
   of 20 on the earlier version of the demo data (now 4 of 20 on the
   current data, and 28 of 160 on fresh made-up data), without losing the
   right person; see [LIMITATIONS.md](LIMITATIONS.md#matching).
5. Record the demo video from [DEMO_SCRIPT.md](DEMO_SCRIPT.md).

### Rules for any change

* The demo story must keep working end to end: the saved search for
  "Tsering Tamang" (58, male) fires when the handwritten camp list L05 is
  published, the check question asks for his home town, "Rasuwa" passes,
  and only row 10 ("छिरीङ तामाङ्ग") is shown. The namesake typed as
  "TSERING TAMANG" (24, Nuwakot) must not rank first.
* The privacy gate must not get weaker: no list view or export, a name plus
  one more detail to search, the check question before any reveal, three
  tries, one row per reveal, and no reveal for children.
* Nothing is published without a person checking every row.
* All data stays made up.
* `pytest` must pass.

## 1. Architecture

```
 volunteer phone                         family phone
   |  photo + site + list type + date      |  name (any script) + 1 more detail
   v                                        v
 POST /api/scan  --->  extraction  --->  draft rows  ---> volunteer checks every row
                       (cache | vision | Tesseract)            |
                                                               v
                                          POST /api/postings/{id}/publish
                                                               |
                         records (SQLite) <--------------------+
                               |                               |
                 POST /api/search                  saved searches re-run on publish
                               |                               |
                         matches with "why"  <-----------------+
                               |
                    privacy gate (check question)
                               |
                    reveal: one-row crop, site, date, next step
```

| Layer | Choice | Why |
|---|---|---|
| Server | Python 3.12, FastAPI, Uvicorn (`app/main.py`) | one process, simple to host |
| Storage | SQLite (`data/diyo.db`), photos in `data/uploads/` | no setup; demo data reseeds on start |
| Extraction | vision model through an HTTP API, Tesseract 5 fallback (`app/extract.py`) | best measured accuracy, with an offline fallback |
| Matching | `indic-transliteration` + `rapidfuzz` with our own sound-key rules (`app/match.py`) | Devanagari, Tamil, Telugu and Latin names compared with each other |
| Privacy | `app/gate.py` | one place for every disclosure rule |
| Front end | plain HTML, vanilla JS, one CSS file (`app/static/`) | mobile first, no build step |
| Deploy | one `Dockerfile`, `render.yaml` | free hosting, one link for reviewers |

Configuration is by environment variable: `ANTHROPIC_API_KEY` (optional;
without it new photos fall back to Tesseract), `SCAN_MODEL` (vision model id),
`VOLUNTEER_CODE` (default `demo`), `DEMO_MODE` (default `1`: load the made-up
demo lists on start), `PORT` (default 7860).

## 2. Data model

| Table | Holds | Key fields |
|---|---|---|
| `postings` | one photographed list | site, list_type, photo_date, photo_path, status (`draft` / `published`), raw extraction |
| `records` | one checked row of a published list | posting_id, row_no, name, age, sex, place, note, row box in the photo |
| `watches` | a family's saved search | private token, the search, optional contact |
| `matches` | a possible match shown to a searcher | record_id, watch_id, confidence, reasons, wrong-answer count, reveal key, seen |

List types: `injured`, `rescued`, `sheltered`, `missing`, `dead`,
`unidentified`.

## 3. Extraction pipeline

`extract_rows(image_bytes, hint_script=None)` returns:

```json
{
  "engine": "vision" | "tesseract" | "cache",
  "image_w": 1600, "image_h": 1200,
  "title": "शिक्षण अस्पताल, महाराजगंज — घाइतेहरूको सूची",
  "list_date": "२०८३/०५/१३",
  "rows": [
    {"row_no": "1", "name": "मीना अधिकारी", "age": "२७", "sex": "म",
     "place": "कास्की, पोखरा-१२", "note": "",
     "box": [120, 340, 1480, 392],
     "unclear": ["age"]}
  ],
  "warnings": []
}
```

Engines are tried in this order:

1. **Cache.** If the photo's SHA-256 matches a demo list in
   `seed/postings.json`, the stored reading is returned. This is what the
   public demo shows: it has no API key, so "Read list" on the sample lists
   returns this stored reading and no model runs. In demo mode without a key,
   other photos are refused with a message.
2. **Vision model.** The photo is resized (long edge at most 2576 px), sent
   with a fixed instruction and a JSON schema, and the model returns rows
   plus a pixel box per row, scaled back to the original photo. It must copy
   text exactly as written in its original script, never translate or
   correct names, and mark fields it is unsure of as `unclear` instead of
   guessing. A refusal or API error becomes a message a volunteer can read.
3. **Tesseract** (only with `DEMO_MODE=0`). `nep`, `hin`, `tam`, `tel` and `eng` language packs, one
   row per text line, whole line in `name`, flagged as low accuracy.

Which scripts are read. The vision path is asked to read Devanagari, Tamil,
Telugu and Latin. On public handwriting samples it reads clean Tamil and
English words well, Devanagari words less well, and real handwritten Nepali
lines only about half right (see [LIMITATIONS.md](LIMITATIONS.md)). It
cannot read handwritten Tibetan: it writes fluent but made-up text. Tibetan
lists are therefore read by a person only: a volunteer who reads Tibetan
adds the rows by hand on the volunteer screen. The app does not yet detect
Tibetan by itself. Telugu handwriting has not been tested.

The safety net is not the model. Every field the model is unsure of is
marked `unclear` and highlighted, and a volunteer checks every row against
its crop of the photo before anything can be matched. For Nepali the
instruction also says to copy names letter by letter, never to fill a gap
with a known name or word, and to mark confusable digits and Bikram Sambat
dates unclear; ages that cannot be right (over 110, no digits, mixed digit
scripts) and impossible list years are marked unclear by code. On held-out
Nepali lines this did not make reading more accurate, but it left only 3 of
37 unmarked words wrong, against 22 of 62 before.

## 4. Human check before anything is saved

The volunteer screen (`scan.html`) shows each row next to its crop of the
photo, highlights unclear fields, and has a "checked against photo" toggle
per row. Rows can be fixed, deleted or added. `POST
/api/postings/{id}/publish` refuses the whole list if any remaining row is
not checked. Machine reading alone never creates a record.

## 5. Cross-script matching

Every name, in any supported script, is reduced to a rough Latin "sound key":
transliterate Devanagari, Tamil or Telugu to Latin, lower-case, fold
aspirated and retroflex consonants and long vowels together, collapse
doubled letters, and handle common spelling variants (sh/s, v/w/bh, ph/f).
Keys are compared with fuzzy token similarity, so "Shrestha", "श्रेष्ठ" and
"Sresta" land close together, and so do "Tsering", "Chhiring", "छिरिङ" and
"छिरीङ", or "Selvam", "செல்வம்" and "सेल्भम".

* Tamil initials (`க.`, `K.`) are ignored.
* Age nudges the score and tolerates differences of several years, because
  ages on lists are often estimates and are the field read worst.
* Sex and home area add to the score when given.
* A name-only similarity is never reported as a strong match.
* Each match carries "why" lines phrased only in terms of what the searcher
  typed, for example "name sounds very similar to what you typed (97%),
  compared across scripts (Latin to Devanagari)".

Chinese and Tibetan renderings are not transliterated and only match text in
the same script.

### Why three outcomes, and a person decides

The design follows the oldest idea in record linkage. Fellegi and Sunter
(1969) sort each pair of records into three groups: a link, a non-link, and
a "possible link" that goes to a person for review [53]. Binette and Steorts
(2022) review how the field has built on that since [54]. Diyo uses the same
three-way split, but moves the line so that nothing is ever a link on its
own:

* Below the threshold (0.7, and a name similarity under 0.7 caps the score):
  a non-match, never shown.
* Held back: the name is similar, but nothing else the searcher gave agrees
  with the list, or something clearly disagrees (an age more than 15 years
  off, a different sex, a typed name part with no partner on the list, or
  age and home area both loosely off). Its score is capped below the
  threshold, so it is never shown or alerted.
* At or above it: a possible match, shown in a band (`strong`, `medium`,
  `weak`) with its "why" lines.
* Confirmed: only by a person, in person, at the ward desk, Red Cross or
  police. Diyo has no "confirmed" state.

Diyo borrows the decision structure, not the statistics. Fellegi-Sunter
weights come from estimated agreement probabilities; Diyo's score is a
hand-set weighted similarity (name 0.6, age 0.15, sex 0.1, place 0.15) that
has not been fitted to data. Its error rates on made-up data are in
[LIMITATIONS.md](LIMITATIONS.md#matching).

Names are the hard part. Work on Indian datasets shows that one Devanagari
name becomes several Latin spellings ("Bhairoo", "Bheru") and that standard
fuzzy matching built for Latin script gives many false matches on them
[55]. That is why Diyo compares sound keys after transliteration rather
than raw strings, and why it reports false alarms (4 of 20 searches for
people on no list still show a possible match) instead of only the demo
that works.

Numbers in square brackets refer to [SOURCES.md](SOURCES.md). Research by
Sai Giridhar Chitturi.

## 6. HTTP API

All JSON. Volunteer endpoints need the header `X-Volunteer-Code`.

| Method, path | Body | Response |
|---|---|---|
| `POST /api/scan` (volunteer) | multipart: `photo`, `site`, `list_type`, `photo_date`, optional `hint_script` | `{"posting_id", "extraction", "photo_url"}`, posting is a draft |
| `GET /api/postings/{id}/photo` (volunteer) | | JPEG |
| `GET /api/postings/{id}/rowcrop/{i}` (volunteer) | | JPEG crop of one row |
| `POST /api/postings/{id}/publish` (volunteer) | `{"rows": [... "checked": true]}` | `{"published", "records", "alerts_created"}`; 400 if a row is unchecked |
| `POST /api/search` | `{"name", "age", "sex", "place"}`: name plus at least one more | `{"matches": [Match]}` |
| `POST /api/watch` | same as search, optional `contact` | `{"token", "watch_url"}` |
| `GET /api/watch/{token}` | | the saved search and its alerts |
| `POST /api/match/{id}/check` | `{"answer"}` | `{"ok": true, "reveal": Reveal}` or `{"ok": false, "tries_left"}` |
| `GET /api/match/{id}/crop?k=` | | JPEG of the one matching row |
| `GET /api/stats` | | counts only |
| `GET /api/health` | | `{"ok", "vision", "demo"}` |

A `Match` holds a match id, confidence, band (`strong` / `medium` /
`weak`), the "why" lines, whether the person may be a minor, the check
question, and a gentle phrase for the kind of list. It holds no site, no
listed name and no photo link. A `Reveal` holds the site, list type, photo
date, the name as written, a link to the one-row crop and the next step,
for example: "Ask at the ward desk of the teaching hospital and show this
list photo from 30 Aug 2026. This is a possible match, not a confirmation."

## 7. Privacy gate

1. No endpoint lists records or postings to the public, and there is no bulk
   export.
2. A search needs a full name (at least two name parts) plus at least one more detail. When the list gives a ward number, the home-area answer must include it; the district alone is shared by everyone from the affected area.
3. Before revealing where a match was posted, the app asks for a detail the
   searcher did not give (home place first, then age, then sex). A correct
   answer is a close place match or an age within 5 years. Three wrong
   answers lock that match for that searcher. Requests are rate-limited per
   IP.
4. Records of anyone under 18 are never revealed. The family gets a
   reference code to give to the Red Cross or police desk.
5. Crops show one row only, never the whole sheet.
6. The app never says a person is dead. Lists of the dead or unidentified
   are described as "a list posted at a morgue or about people not yet
   identified", and every reveal says "possible match, confirm in person".

Why these rules. In 2026, scammers took phone numbers and photos that
families had posted publicly and used them to ask contacts for money [33].
After the 2015 earthquakes, at least 245 children were stopped from being
trafficked or wrongly placed in care homes within two months [34], and by
5 Oct 2026, 542 unaccompanied or separated children had been profiled [32].
The rules above follow the principles of the Family Links Network Code of
Conduct on Data Protection [56] and the ICRC Handbook on Data Protection in
Humanitarian Action [57]: collect only what tracing needs, show it only to
the person it concerns, and protect children first. A real deployment would
have to be run by a member of that network (for example the Nepal Red Cross)
under its own data protection rules, with consent and deletion rules that
this prototype does not have.

## 8. Saved searches and alerts

A family can turn any search into a watch and gets a private link
(`watch.html#token`). When a list is published, every watch is run against
the new records only; each new possible match becomes an alert. The watch
page polls every 15 seconds and can show a browser notification. Alerts go
through the same check question as a normal search.

## 9. Testing

* `pytest` runs offline: matcher cases, the extraction cache and Tesseract
  paths, and the API (publish refuses unchecked rows, privacy rules, alerts
  firing on publish).
* Cross-script checks: "Shrestha" finds "श्रेष्ठ"; "Murugan" finds
  "க. முருகன்"; "Lakshmi Reddy" finds "లక్ష్మి రెడ్డి"; "Ram Tamang" is not a
  strong match for "राम थापा".
* Privacy checks: search responses carry no site, listed name or photo URL;
  the crop endpoint refuses requests without the reveal key; minors never
  reveal; three wrong answers lock.
* Reading accuracy is measured separately with `eval/` (see
  [`eval/RESULTS.md`](../eval/RESULTS.md) and [LIMITATIONS.md](LIMITATIONS.md)).

## 10. Deploy

The Docker image installs Tesseract with the five language packs, copies
`app/` and `seed/`, and starts `uvicorn app.main:app` on `$PORT`. It needs
no persistent disk: in demo mode the made-up lists are reloaded on every
start. `render.yaml` describes a free Render web service built from this
Dockerfile; the API key is optional.

## 11. Out of scope

SMS or email alerts, face matching, user accounts, real data, a real
deployment, Chinese and Tibetan transliteration, machine reading of Tibetan,
and a translated interface.
