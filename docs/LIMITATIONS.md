# Limitations

Read this before quoting any number from Diyo.

## It is a demo, not a service

* **Every person, list and photo is made up.** No real data has been used.
* **Not deployed for real, and not ready to be.** A real deployment needs a
  humanitarian partner (for example the Nepal Red Cross, under ICRC Restoring
  Family Links rules), consent and deletion rules, data protection review,
  and trained volunteers on the ground. We do not have that partner.
* **The public demo uses the volunteer code `demo`**, so anyone can publish
  a list. A real deployment would give codes only to trained volunteers.
* **No model runs in the public demo.** No API key is set, so "Read list" on
  the two sample lists (L04 and L05) shows a reading stored with the made-up
  data, and any other photo gets a clear message instead of being read. The
  real reading path (vision model, then a person checks every row) is in
  `app/extract.py`; it was tested separately, with the caveats below, and it
  runs only when an API key is set.

## Reading photos (OCR)

Full results and method: [`eval/RESULTS.md`](../eval/RESULTS.md).

| Engine | Test set | Rows | Names read exactly | Ages right |
|---|---|---|---|---|
| Vision model | ordinary wall photos | 120 | 100% | 100% |
| Vision model | very poor photos | 48 | 94% | 71% |
| Tesseract 5 (offline) | ordinary wall photos | 120 | 34% | n/a |
| Tesseract 5 (offline) | very poor photos | 48 | 0% | n/a |

Caveats:

1. **The "handwriting" is a handwriting font**, not real handwriting. Real
   handwritten lists will be harder. We have not tested lists written by hand.
2. **The vision numbers did not go through the app's own API call.** We had no
   API key during the test, so the same model family read each image directly,
   without the answer key, and the readings were scored with `eval/score.py`.
   The name lists the generator draws from were prepared with the same model
   family, which may make the names easier for it to read. With a key,
   `eval/run_vision.py` scores the app's own pipeline; we have not run it yet.
3. **168 rows is small**, and the lists are tidy tables. Real wall lists have
   crossed-out rows, margin notes, overlapping sheets and glare.
4. **Ages are the weakest field** in poor photos (digits such as १/९ and ३/५
   blur together). The matcher therefore treats age as a loose hint.
5. **Without an API key, new photos are not read well, or at all.** In demo
   mode (the default) they are refused; with `DEMO_MODE=0` they fall back to
   Tesseract, which scored far lower (table above). Disaster areas often have
   neither internet nor a key; offline capture with later reading is not
   built.

## Matching

Run `python eval/match_eval.py` (made-up searches in `dataset/data/queries.csv`
against 375 made-up rows on 12 lists):

| Measure | Result |
|---|---|
| Searches for a listed person where that person ranks first | 89 of 91 (98%) |
| ... where that person is in the top three | 91 of 91 (100%) |
| ... where that person reaches alert level | 90 of 91 (99%) |
| Searches for someone on no list that correctly get no alert-level match | 4 of 20 (20%) |
| Searches for someone on no list that still get a "strong" match | 7 of 20 (35%) |

**False alarms are common.** For people who are on no list, most searches
still turn up a namesake above the alert level, because common names (for
example Tamang, Gurung, Selvam) repeat. This is why every match says
"possible match, confirm in person", why the check question comes before
any reveal, and why the app never says anyone is dead. The searches and the
lists come from the same generator, so real-world spelling drift may be
worse than what we modelled.

Other matching limits:

* Cross-script matching covers Devanagari, Tamil, Telugu and Latin only.
  Chinese and Tibetan renderings of Nepali names (relevant on the
  Nepal-China border) only match text in the same script.

## Made-up data: how credible is it?

The demo data is generated (see [`dataset/README.md`](../dataset/README.md)).
The mix of people (Nepali locals, migrant workers, Indian pilgrims) and the
kinds of lists follow news reports in [SOURCES.md](SOURCES.md). The spelling
drift (romanisation variants, Nepali spellings of Indian names, Tamil
initials, Telugu family-name-first order, estimated or missing ages) is our
own model, not measured from real lists. The Nepali text has not been checked
by a native speaker.

## Privacy

* **The privacy gate raises the bar; it is not a lock.** Someone who already
  knows a family's home village can pass it. Rate limits are per IP and kept
  in memory.
* Three wrong answers lock a listed person for an hour, counted across all
  searches. The flip side: a stranger guessing wrong can also lock out the
  real family for that hour. They can still go to a Red Cross or police desk.
* Records of children are never revealed, but they are still stored. A match
  is treated as a child when the list gives an age under 18 or when the
  searcher typed an age under 18. A child on a list with no age, searched for
  without an age, is not caught by this rule.

## Deploy

* The Docker image builds and runs on Render's free plan
  (https://diyo.onrender.com). If the Tesseract language packages fail to
  install elsewhere, pin the base image to `python:3.12-slim-bookworm`.
* On a free host, data published live is lost when the service restarts or
  goes to sleep (after about 15 idle minutes); the demo lists and the demo
  saved search reload on start, so saved-search links made by visitors stop
  working after a restart.

## What the demo does not do

SMS or email alerts (alerts appear only on the family's private page), face
matching, user accounts, translated interface (English only), PFIF export,
offline capture, real handwriting, and real deployment.
