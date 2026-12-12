# Reading posted lists from photos: test results

Run on 12 Dec 2026, before any app code was written, to decide whether the
idea works at all and which engine to use.

## Test set

All lists and people are invented. `eval/make_lists.py` renders lists of 12
rows (name, age, sex, home address) the way they appear on walls after a
disaster: hospital, police, army camp, morgue and relief camp lists. It writes
an answer key (`truth.json`) that the reader never sees.

* **Normal set** (`eval/samples/normal`, 10 lists, 120 rows): printed and
  handwriting-style Nepali (Devanagari, with Devanagari digits), Tamil, Telugu
  and English. One flat scan per script style; the rest are "wall photos":
  paper on a wall, shot at an angle, uneven light, a shadow band, blur, noise,
  JPEG compression, phone resolution.
* **Hard set** (`eval/samples/hard`, 4 lists, 48 rows): the same, but darker,
  much blurrier, steeper angle, and only 800 px wide.

Scoring (`eval/score.py`): a name counts as found only if it is read exactly
(after Unicode normalisation). We also report character error rate for names,
and exact accuracy for age and sex.

## Results

| Engine | Set | Rows | Names exactly right | Name char. error | Ages right | Sex right |
|---|---|---|---|---|---|---|
| Vision model (Claude Opus 5.5) | normal | 120 | **100%** | 0.0% | 100% | 100% |
| Vision model (Claude Opus 5.5) | hard | 48 | **94%** | 1.6% | 71% | 100% |
| Tesseract 5 (best of two page modes) | normal | 120 | 34% | 17% | n/a | n/a |
| Tesseract 5 | hard | 48 | 0% | 70% | n/a | n/a |

Tesseract read the clean flat printed Nepali scan well (83% of names) but
fell apart on wall photos and handwriting-style text.

What the vision model got wrong on the hard set: 14 of 48 ages (digits such as
१/९, ०/६, ३/५ that blur together), 3 Tamil initials (சு. read as க.), and one
handwriting-style Nepali name read as a different common name.

## What this means for the design

* Every row is checked by a person against the photo before it is saved.
* Matching leans on the name; age only nudges the score and tolerates
  differences of up to about 7 years.
* Initials in Tamil names are ignored for matching.

## Limits of this test (read before quoting the numbers)

1. **The "handwriting" is a handwriting font**, not real handwriting. Real
   handwritten lists will be harder. The fix is a test on lists written by hand
   by people, which we have not done yet.
2. **The vision results were not produced through the app's API call.** We had
   no API key during the test, so the same model family read each image inside
   our development session, without access to the answer key, and wrote its
   reading to `vision_rows.json`. The session that read the images also wrote
   the name lists the generator draws from, which may make familiar names
   easier to read. The app's own pipeline can be scored with
   `eval/run_vision.py` once a key is set; we will publish that number if we
   get to run it.
3. 168 rows is small, and the lists are tidy tables. Real wall lists have
   crossed-out rows, notes in margins, several lists overlapping, and glare
   from plastic sleeves.
4. Character error is measured on names only.

Reproduce: `python eval/make_lists.py OUT 7`, `python eval/make_lists.py OUT
99 hard`, then `python eval/score.py OUT/truth.json tesseract OUT/img` or
`python eval/score.py OUT/truth.json rows ROWS.json`.
