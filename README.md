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

### Try it in two minutes

1. On the home page, search for `செல்வம்` (Tamil for Selvam), age `62`, sex
   Male. Tap "Watch for new lists" and keep the private link it gives you.
2. Open **Volunteer** in the menu (`/scan.html`), enter the code `demo`, tap
   "Use sample list L05", then "Read list".
3. Tick "Checked against photo" on all 12 rows and tap "Publish".
4. Open your private link: a new possible match. Answer the home-town
   question with `Trichy` to see the one row from the photo.

The free server sleeps after about 15 idle minutes, so the first visit can
take up to a minute. When it sleeps or restarts, everything resets to the demo
data. This demo has no photo-reading service, so it reads only the sample
lists; see [docs/LIMITATIONS.md](docs/LIMITATIONS.md).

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
| [dataset/README.md](dataset/README.md) | The made-up demo dataset and how it was built |
| [eval/RESULTS.md](eval/RESULTS.md) | Photo-reading test results |

## The problem

After a large disaster, the first record of who survived, who is in hospital
and whose body is waiting to be named is often a sheet of paper taped to a
wall. Families go from site to site reading them.

* After the 26 Aug 2026 Bhotekoshi flood in Rasuwa, Nepal, families fanned out
  across more than ten districts. At Kathmandu's Teaching Hospital, "thousands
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
attention: in Japan in 2011, about 5,000 volunteers typed in more than 10,000
photos of shelter lists by hand because OCR of the time could not read them
([Google 3.11 record, ch. 7][g311]). That only works while the world is
watching.

In Nepal the headlines have moved on. On 2 Dec 2026 the government declared
3,915 missing people dead ([Annapurna Express][ae], [Malay Mail][mm]), while
5,285 people had been officially reported missing in October and only 112
bodies had been formally identified. By our count from those public figures,
about 1,370 people are neither declared dead nor reported found, and we found
no public accounting for them ([Nepalnews][nn]). 288-290
Indian nationals were also reported missing ([The Wire][wire]), which is why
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
   never the whole sheet. Children (under 18) are never revealed; the family
   gets a reference code for the Red Cross or police desk.
6. **Saved search with alerts.** A family can keep a search running. When any
   newly scanned list holds a possible match, their private page shows an
   alert.

The tool never tells anyone a person is dead. It says "possible match, confirm
in person" and names the desk to ask.

## How well does it read photos?

See [`eval/RESULTS.md`](eval/RESULTS.md). On 120 invented rows photographed
on walls at an angle, the vision model read 100% of names exactly; on 48 rows
in very poor photos, 94% of names but only 71% of ages. The free offline OCR
engine (Tesseract) read 34% and 0%. Read the limits of that test before
quoting it.

Matching: on 91 made-up family searches for listed people, the right person
ranked first 89 times (`python eval/match_eval.py`). Namesakes are common, so
searches for people on no list often still find a possible match; see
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
(without it, the demo lists are served from a cache and new photos fall back
to Tesseract), `SCAN_MODEL` (default `claude-opus-5-5`), `VOLUNTEER_CODE`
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
* **Handwriting is untested on real handwriting.** Our test used handwriting
  fonts. Ages are the weakest field in poor photos.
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

* Nepal flood finders that search typed records: [Khoj](https://khoj-nepal-floods.vercel.app),
  `india-nepal-petition/rasuwa-flood-finder`,
  `mayhem82/central-missing-person-resolution`, rasuwaflood.org. None of them
  read photos of posted lists; Diyo could feed them.
* ICRC Restoring Family Links / Trace the Face and the Nepal Red Cross: the
  official tracing services.
* Google Person Finder and the PFIF standard (Japan 2011, Nepal 2015).
* Face-matching tools (NLM ReUnite/FaceMatch, IBM long-way-home): photos of
  people, not lists.

## License

License: MIT. See [LICENSE](LICENSE).

## Data and sources

No real people. Demo lists are generated by `eval/make_lists.py` and the demo
data scripts. Facts above come from the linked news reports.

[kp27]: https://kathmandupost.com/national/2026/08/27/from-army-camps-to-hospitals-families-desperately-search-for-missing-members
[kp31]: https://kathmandupost.com/national/2026/08/31/in-search-of-the-missing-families-fan-out-across-nepal-after-bhotekoshi-flood
[na]: https://www.newarab.com/features/families-still-searching-after-nepals-deadly-flood
[g311]: https://www.google.org/crisisresponse/kiroku311/chapter_07.pdf
[npr]: https://www.npr.org/2023/04/28/1172684273/quake-survivors-in-turkey-line-up-to-file-damage-claims-missing-person-reports
[ae]: https://theannapurnaexpress.com/story/69266/
[mm]: https://www.malaymail.com/news/world/2026/12/03/nepal-declares-3915-missing-dead-after-august-glacier-flood-54-of-them-malaysians/245766
[nn]: https://english.nepalnews.com/s/feature/buried-under-debris-erased-from-the-record/
[wire]: https://thewire.in/environment/nepal-tibet-flash-floods-288-indian-nationals-missing-200-stranded-in-china
[kt]: https://www.khaleejtimes.com/world/mena/in-libyas-devastated-derna-families-still-search-for-the-missing
