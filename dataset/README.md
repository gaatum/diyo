# Made-up demo dataset

Everything here is fictional. Names are random combinations of common name
parts, with random ages and places, so no row describes a real person. Every
demo image carries a "SYNTHETIC DEMO" footer, and every institution on it is
marked "(demo)" or "नमूना".

## Files

| Path | What it is |
|---|---|
| `data/people.csv` | 300 made-up people with ground truth: group, sex, age, home, outcome, and the name in Latin, Devanagari, Tamil and Telugu |
| `data/lists.csv` | 12 posted lists (site, district, date, list type, script, style). L01-L08 have images in `seed/img/`; L09-L12 are data only |
| `data/records.csv` | 375 appearances of people on lists, written the way that list's writer would write them |
| `data/queries.csv` | 111 family searches with known answers: 91 for listed people, 20 for people on no list |
| `data/summary.json` | Counts and the random seed |
| `scripts/lexicon.py` | Name parts and their real spelling variants in four scripts |
| `scripts/make_dataset.py` | Builds `data/` (seeded, same output every run) |

`seed/src/lists.csv` and `seed/src/records.csv` are copies of the files here;
the app's demo data is built from them.

## The 8 list images (`seed/img/`)

| File | Kind | Script | Hard part |
|---|---|---|---|
| L01_hospital_injured_printed.png | Hospital injured list | Devanagari, printed | Mixed Devanagari and Latin digits |
| L02_unidentified_bodies_board.png | Unidentified bodies notice | Devanagari, printed | No names; age ranges and clothing only |
| L03_rescue_camp_typed.png | Rescue camp register | Latin, typed | Uneven typewriter ink, upper case, romanisation drift (VEMULLA, REDY) |
| L04_teaching_hospital_angled_photo.jpg | Hospital admissions | Devanagari, printed | Phone photo at an angle, taped to a wall, blur and shading |
| L05_relief_camp_handwritten.jpg | Relief camp arrivals | Devanagari, handwritten style | Handwriting font with jitter, ruled paper, crossed-out marks |
| L06_tamil_helpline_missing.png | State helpline family reports | Tamil, printed | Initial + given name convention ("க. செல்வம்") |
| L07_telugu_association_handwritten.jpg | Community association family reports | Telugu, handwritten style | Family-name-first order, handwriting font |
| L08_ward_declaration_notice.png | Ward notice before the death declaration, 3-day objection window | Devanagari, printed | Body text above the table |

## Demo story

* P001 "K. Selvam", 63, a pilgrim from Tiruchirappalli. His daughter searches
  in Tamil for "செல்வம்" (query Q001). His family's own report is on L06 and
  L09. He appears as a sighting only on the handwritten camp list L05, row 10:
  "के. सेल्भम ६३ पु तिरुची, तमिलनाडु". Scanning L05 triggers the alert.
* P002 "R. Selvam", 31, from Salem, is the near-namesake that must not rank
  first.
* P003 and P004 are two "Pasang Tamang" from Rasuwa, aged 44 and 19.
* P005 is a 12-year-old boy, used to show that children's records are never
  displayed.

## How the spelling drift was modelled, and why it is credible

* **Who is in the data.** About two thirds are Nepalis (Rasuwa and Nuwakot
  locals, plus workers from other districts); about one third are Indian
  pilgrims from Tamil Nadu, Telangana, Andhra Pradesh, Uttar Pradesh and
  Bihar, following reports of missing pilgrims (ThePrint/PTI, 26 Aug 2026;
  Siasat, 2 Sep 2026).
* **What kinds of lists.** Hospital lists, unidentified-body photo boards,
  camp registers and family reports are the list types described in
  Kathmandu Post coverage (27 and 31 Aug 2026). The ward objection notice
  follows the verification process the Kathmandu Post described on 15 Oct
  2026.
* **How names drift.** Each name part has the spellings that really occur for
  it: romanisation variants (Shrestha/Shresta, Poudel/Paudel/Poudyal,
  Chhiring/Tsering), Nepali pronunciation of Indian names (va written as bha:
  सेल्वम becomes सेल्भम; sha written as sa), short and long vowels swapped,
  Telugu family-first order flipped on English lists, Tamil initials, ages
  estimated or left blank, Devanagari and Latin digits mixed.
* **Measured result.** 45% of named records differ from the person's
  standard spelling in that script; 110 people appear on two or more lists;
  54 people are written in two or more scripts; 91 people share a full
  standard name with someone else; 39 records have no age.
* **Limits.** The drift rules are our own model, not measured from real
  lists. Handwriting is a font with jitter, which is easier than real
  handwriting. The Nepali text has not been checked by a native speaker.

Full sources: [`docs/SOURCES.md`](../docs/SOURCES.md).

## Rebuild

```
python dataset/scripts/make_dataset.py dataset/data
python seed/build_seed.py FONT_DIR        # renders seed/img and row boxes
python seed/build_postings.py             # writes seed/postings.json
python eval/match_eval.py                 # scores matching on data/queries.csv
```

Fonts (SIL Open Font License, from the google/fonts repository): Noto Sans and
Noto Serif Devanagari, Noto Sans Tamil, Noto Sans Telugu, Noto Sans Mono,
Noto Sans, Kalam, Mallanna. Rendering needs Pillow with libraqm.
