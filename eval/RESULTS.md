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

## Real handwritten Nepali lines (public dataset)

To see how reading holds up on real Nepali handwriting, we scored 44 line
images of handwritten Nepali (school notebooks and forms, phone photos) from
the public Hugging Face dataset `thegauravgiri/nepali-ocr-dataset`. Its license
is not stated, so the images are not in this repository. The labels contain
visible errors, so every number below is rough.

The same model family read each line inside our development session, as in
the test above, not through the app's API call. We read all 44 lines twice:
once with the old instructions, and once with stricter ones that are now in
`app/extract.py` (copy names letter by letter, never fill a gap with a known
name or word, mark unclear digits and dates). The stricter rules were written
on 22 lines and then frozen before the other 22 were opened.

| Held-out 22 lines | Old instructions | Stricter instructions |
|---|---|---|
| Character error rate | 21% | 33% |
| Words read exactly | 57% | 56% |
| Wrong words with no warning | 22 of 62 read | **3 of 37** not marked unclear |
| Words marked unclear that were wrong | (no marking) | 17 of 22 |

What this shows: the stricter instructions did **not** make the reading more
accurate. On these lines the error rate was worse, mostly because one line was
read only in part and because we also enlarged and split the images, which did
not help. What changed is that most wrong words were marked unclear instead of
being given as a confident answer. (In the first reading, two unclear words
were replaced by common names. Neither happened in the second reading, but we
had seen those labels by then, so this is not evidence.) In Diyo an unclear field is highlighted for
the volunteer, who checks every row against the photo before it can be
matched. The app also now marks an age as unclear when it cannot be right
(over 110, no digits, or mixed digit scripts) and warns about an impossible
year in the list date. These checks cannot catch a plausible wrong digit, such
as 2079 read for 2063.
