---
title: Diyo
emoji: 📋
colorFrom: green
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# Diyo

*Diyo (दियो) is Nepali for a small oil lamp, the kind lit to keep watch.*

**Photograph a list on a wall. Let a family find their person in it, safely, even weeks after the formal search is over.**

> Demo only. Every person, list and photo in this app is made up.

**Live demo:** https://diyo.onrender.com (volunteer code: `demo`)

### Why it matters, in short

* **The count of the missing was never reconciled.** On 2 Dec 2026 Nepal
  declared 3,915 people missing in the Bhotekoshi flood dead
  ([Annapurna Express][ae]). Only 112 of 1,451 recovered bodies have names
  ([Malay Mail][mm]). The disaster agency counted 5,285 missing and warned the
  count may include duplicates and rescued people ([NDRRMA][sr25]); by 8 Nov
  only 2,294 had verified details ([Onlinekhabar, 8 Nov][ok]).
* **The same person shows up more than once, and some of the "missing" are
  alive.** Officials in 75 districts were told to reconcile people registered
  both at home and in Rasuwa or Nuwakot ([Nepal News, 21 Sep][nn21]); 19 of 82
  people reported missing from Kailali were back in touch within three days
  ([Nepal News, 29 Aug][nn29]).
* **Families pay for the gap.** Relief of Rs 200,000 per death waited on
  verified lists ([Onlinekhabar, 9 Nov][ok9]), and families searched hospital
  by hospital in at least six districts ([Kathmandu Post, 31 Aug][kp31]).
* **Few are working on the hard part.** A government app, a Prime Minister's
  Office portal, Red Cross desks and volunteer sites each collect lists. Few
  reconcile names across scripts and spellings, and none we found reads the
  paper lists ([docs/RELATED_WORK.md](docs/RELATED_WORK.md)).

More, with every source: [docs/IMPORTANCE.md](docs/IMPORTANCE.md). Research by
Sai Giridhar Chitturi.

### Try it in two minutes

1. On the home page, tap "Search for someone" (or open `/search.html`), then
   search for `Tsering Tamang`, age `58`, sex Male. You find him on a ward
   notice of people about to be declared dead, written in Nepali as
   "छिरिङ तामाङ". A 24-year-old with exactly the same spelling is held back.
   Tap "Watch for new lists" and keep the private link it gives you.
2. Open **Volunteer** in the menu (`/scan.html`), enter the code `demo`, tap
   "Use sample list L05" (a handwritten relief-camp list from 31 August),
   then "Read list". In this public demo, "Read list" shows a stored reading
   of this made-up sample list; no model runs (see below).
3. Tick "Checked against photo" on all 12 rows and tap "Publish".
4. Open your private link: a new possible match, row 10, "छिरीङ तामाङ्ग".
   Answer the home-town question with `Rasuwa` to see the one row from the
   photo.

The free server sleeps after about 15 idle minutes, so the first visit can
take up to a minute. When it sleeps or restarts, everything resets to the demo
data.

**What the live demo does and does not show.** The public demo has no API
key, so no vision model runs on it. "Read list" on the two sample lists (L04
and L05) shows a reading stored with the made-up data, and any other photo
gets a message instead of being read. The real reading path (vision model,
then a person checks every row) is in `app/extract.py` and was tested
separately on made-up wall photos: see [How well does it read
photos?](#how-well-does-it-read-photos) and
[docs/LIMITATIONS.md](docs/LIMITATIONS.md).

## Documentation

What is being built, what is out of scope and what remains: see
[Scope and status](docs/DESIGN.md#scope-and-status).

| Document | What is in it |
|---|---|
| [docs/IMPORTANCE.md](docs/IMPORTANCE.md) | Why this problem matters, with numbers and sources |
| [docs/DESIGN.md](docs/DESIGN.md) | Architecture, data model, API, extraction, matching, privacy gate, alerts, tests, deploy |
| [docs/LIMITATIONS.md](docs/LIMITATIONS.md) | What the results do and do not show, and what the demo does not do |
| [docs/RELATED_WORK.md](docs/RELATED_WORK.md) | Other projects working on this and how Diyo differs |
| [docs/SOURCES.md](docs/SOURCES.md) | Every source we rely on |
| [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) | The two-minute demo, shot by shot |
| [docs/VISUAL_DESIGN.md](docs/VISUAL_DESIGN.md) | The visual design: colors, type, and why a match is the only gold on the page |
| [dataset/README.md](dataset/README.md) | The made-up demo dataset and how it was built |
| [eval/RESULTS.md](eval/RESULTS.md) | Photo-reading test results |

## The problem

After a large disaster, the first record of who survived, who is in hospital
and whose body is waiting to be named is often a sheet of paper taped to a
wall. Families go from site to site reading them.

* After the 26 Aug 2026 Bhotekoshi flood in Rasuwa, Nepal, families fanned out
  across at least six districts. At Kathmandu's Teaching Hospital, "thousands
  of photographs" were pasted on the walls and lists of the injured were posted
  on hospital walls; photos of 102 unidentified bodies were shown only in
  Pokhara ([Kathmandu Post, 27 Aug][kp27], [Kathmandu Post, 31 Aug][kp31]).
  One relative said: "I have no idea who prepared the list, what it represents
  or whether being on it means my brother is missing or dead"
  ([The New Arab, 8 Sep][na]).
* The same thing happened after the 2011 tsunami in Japan, the 2023 earthquake
  in Turkey and the 2023 Derna flood in Libya ([Google 3.11 record, ch. 7][g311],
  [NPR][npr], [Reuters via Khaleej Times][kt]).

## Why "after the headlines"

The only time this was ever solved at scale, it was solved by headline
attention: in Japan in 2011, about 5,000 volunteers typed in photos of
shelter lists by hand because OCR of the time could not read them
([Google 3.11 record, ch. 7][g311]). That only works while the world is
watching.

In Nepal the headlines have moved on. The 26 Aug 2026 flood began when an
ice-rock avalanche in Nepal's Langtang region dammed and then burst into the
Bhotekoshi River, flooding Rasuwa, Nuwakot and districts downstream; it was
not a glacial lake outburst ([Carbon Brief][cb], [IRDR][irdr]). On 2 Dec 2026
the government declared 3,915 missing people dead ([Annapurna Express][ae],
[Malay Mail][mm]). NDRRMA had counted 5,285 missing since 26 Sep and warned
that the count "may include unidentified bodies, some rescued individuals, and
duplicate entries" ([NDRRMA][sr25]); by 8 Nov verified details had been
published for only 2,294 of them ([Onlinekhabar, 8 Nov][ok]). Only 112 of
1,451 recovered bodies had been formally identified ([Malay Mail][mm]).
5,285 minus 3,915 leaves about 1,370 people in the missing count who were not
declared dead. That is our own arithmetic and not a count of people still
missing, since it may include duplicates and rescued people; we found no
official figure for how many remain missing. Indian pilgrims were among
the missing, including 37 from Tamil Nadu in the first days ([ThePrint][tp])
and pilgrims from Telangana and Andhra Pradesh ([Siasat][sia]), which is why
the demo includes Tamil and Telugu lists. Families who are still searching, or who want to contest a
declaration, now have no volunteers, no news crews and lists that are
being taken down from walls.

Diyo keeps the "photo of a wall list to a searchable record" pipeline
alive with one volunteer and one phone, and a family's search keeps running
after everyone else has left: when any new list is scanned, anywhere, their
saved search checks it.

## What it does

1. **Scan.** A volunteer photographs a posted list and tags the site, the kind
   of list and the date. A vision model reads every row (name, age, sex,
   address) in the original script.
2. **Check every row.** The volunteer compares each row with the photo and
   fixes it. Nothing is published until every row is ticked.
3. **Search across scripts.** A family types a name in Nepali, Tamil, Telugu or
   English. "Shrestha", "श्रेष्ठ" and "Sresta" match each other.
4. **Why this matched.** Each result shows a confidence score and the reasons,
   phrased only in terms of what the family typed.
5. **Privacy gate.** Before seeing where the list was posted, the family must
   answer one detail they did not type (usually the home village). Three
   wrong answers lock the result. Only the one matching row is ever shown,
   never the whole sheet. Children are never revealed when an age under 18 is
   on the list or typed by the searcher; the family gets a reference code for
   the Red Cross or police desk (see [docs/LIMITATIONS.md](docs/LIMITATIONS.md)
   for the gap when no age is known).
6. **Saved search with alerts.** A family can keep a search running. When any
   newly scanned list holds a possible match, their private page shows an
   alert.

The tool never tells anyone a person is dead. It says "possible match, confirm
in person" and names the desk to ask.

## How well does it read photos?

On real handwriting from public research datasets, the vision model read
about half the words on 44 handwritten Nepali lines (character error about
30%), 58% of Hindi words, 78% of Tamil words and 88% of English names
exactly. It cannot read handwritten Tibetan, so Tibetan lists are typed in by
a person. Tesseract, the free offline engine, read almost none of them. These
were read outside the app, mostly on clean single words, so real wall lists
will be harder. Every row is still checked by a volunteer. Full table and
caveats: [docs/LIMITATIONS.md](docs/LIMITATIONS.md#reading-photos-ocr).

On invented lists rendered as wall photos with handwriting fonts, the model
read 100% of names on 120 rows and 94% on 48 very poor rows
([`eval/RESULTS.md`](eval/RESULTS.md)). Those font-based numbers are far
kinder than real handwriting.

Matching: on 91 made-up family searches for listed people, the right person
ranked first 87 times (`python eval/match_eval.py`). Namesakes are common:
4 of 20 searches for people on no list still find a possible match (28 of
160 on 8 fresh made-up datasets); see
[docs/LIMITATIONS.md](docs/LIMITATIONS.md).

## Run it

```bash
pip install -r requirements.txt          # Tesseract is optional, see Dockerfile
uvicorn app.main:app --port 7860
# open http://localhost:7860  (volunteer code: demo)
```

Or with Docker: `docker build -t diyo . && docker run -p 7860:7860 diyo`.

Deploy: on Hugging Face Spaces, create a Docker Space and push this repo (the
front matter at the top of this file configures it). On Render, create a Blueprint from
`render.yaml`. Set `ANTHROPIC_API_KEY` as a secret if you want new photos read by the
vision model; without it, the demo lists still work from the cache.

The public demo uses the volunteer code `demo`, so anyone can publish a list.
A real deployment would give codes only to trained volunteers.

Environment: `ANTHROPIC_API_KEY` to read new photos with the vision model
(without it and with the default `DEMO_MODE=1`, the sample lists are served
from their stored reading and other photos are refused with a message;
Tesseract is used as the fallback only with `DEMO_MODE=0`), `SCAN_MODEL` (default `claude-opus-5-5`), `VOLUNTEER_CODE`
(default `demo`), `DEMO_MODE=1` to load the invented demo lists.

Copy `.env.example` to `.env` to set these locally.

Tests: `pip install -r requirements.txt && pytest` (runs offline, no key
needed). Reading test: `eval/score.py`, `eval/run_vision.py`. Matching test:
`python eval/match_eval.py`.

## Limitations

* **Not deployed for real, and not ready to be.** A real deployment needs a
  humanitarian partner (for example the Nepal Red Cross, under ICRC Restoring
  Family Links rules), consent and deletion rules, and people on the ground.
  We do not have that partner.
* **Real handwriting is read imperfectly.** About half the words on real
  handwritten Nepali lines were right, and the model sometimes swaps or
  invents a name. A volunteer must check every row. Tibetan is not read at
  all, Telugu handwriting is untested, and no real handwritten name list has
  been tested. Ages are the weakest field in poor photos.
* **The privacy gate raises the bar; it is not a lock.** Someone who already
  knows a family's home village can pass it. Rate limits are per IP and in
  memory.
* **Cross-script matching covers Devanagari, Tamil, Telugu and Latin only.**
  Chinese and Tibetan renderings of Nepali names (relevant on the
  Nepal-China border) are not transliterated and match poorly.
* **Common names produce many candidates** (for example Tamang, Gurung).
  Age, sex and home area help but do not solve this.
* **Needs internet and an API key to read new photos well.** Disaster areas
  often have neither. Offline capture with later reading is a roadmap item.
* **English-only interface.**
* Alerts appear on the family's private page; there is no SMS or email.

## Others working on this

* Many groups collect lists; few reconcile them. In 2026 Nepal had a
  government registration app, a Prime Minister's Office portal, Red Cross
  tracing desks, a Tourism Board list, embassy lists and volunteer sites
  (see [docs/RELATED_WORK.md](docs/RELATED_WORK.md)).
* Nepal flood finders that search typed records: [Khoj](https://khoj-nepal-floods.vercel.app),
  `india-nepal-petition/rasuwa-flood-finder`,
  `mayhem82/central-missing-person-resolution`, rasuwaflood.org. None we found
  reads photos of posted lists or explains each match across scripts; Diyo
  could feed them.
* ICRC Restoring Family Links / Trace the Face and the Nepal Red Cross: the
  official tracing services.
* Google Person Finder and the PFIF standard (Japan 2011, Nepal 2015).
* Face-matching tools (NLM ReUnite/FaceMatch, IBM long-way-home): photos of
  people, not lists.

## License

License: MIT. See [LICENSE](LICENSE).

## Data and sources

No real people. Demo lists are generated by `eval/make_lists.py` and the demo
data scripts. Facts above come from the linked reports; the full list, with
notes on where sources disagree, is in [docs/SOURCES.md](docs/SOURCES.md).
Research by Sai Giridhar Chitturi.

[kp27]: https://kathmandupost.com/national/2026/08/27/from-army-camps-to-hospitals-families-desperately-search-for-missing-members
[kp31]: https://kathmandupost.com/national/2026/08/31/in-search-of-the-missing-families-fan-out-across-nepal-after-bhotekoshi-flood
[na]: https://www.newarab.com/features/families-still-searching-after-nepals-deadly-flood
[g311]: https://www.google.org/crisisresponse/kiroku311/chapter_07.pdf
[npr]: https://www.npr.org/2023/04/28/1172684273/quake-survivors-in-turkey-line-up-to-file-damage-claims-missing-person-reports
[ae]: https://theannapurnaexpress.com/story/69266/
[mm]: https://www.malaymail.com/news/world/2026/12/03/nepal-declares-3915-missing-dead-after-august-glacier-flood-54-of-them-malaysians/245766
[kan]: https://ekantipur.com/news/2026/10/08/en/179145471290229291.html
[ok]: https://english.onlinekhabar.com/ndrrma-details-missing-bhotekoshi-floods.html
[cb]: https://www.carbonbrief.org/?p=82526
[irdr]: https://www.preventionweb.net/quick/104127
[sr25]: https://nset.org.np/wp-content/uploads/2026/09/Situation-Report-25_NDRRMA_26-Sept-2026.pdf
[tp]: https://theprint.in/india/nepal-floods-37-tourists-from-tamil-nadu-77-isha-foundation-members-among-those-missing/3025952/
[sia]: https://www.siasat.com/nepal-floods-telangana-andhra-pilgrims-missing-kin-await-word-3535061/amp/
[kt]: https://www.khaleejtimes.com/world/mena/in-libyas-devastated-derna-families-still-search-for-the-missing
[nn21]: https://english.nepalnews.com/s/nation/authorities-begin-verification-of-missing-persons-data-from-bhote-koshi-flood/
[nn29]: https://english.nepalnews.com/s/nation/19-kailali-people-missing-since-devastation-restore-communication-with-families/
[ok9]: https://english.onlinekhabar.com/bhotekoshi-relief-remains-stalled.html
