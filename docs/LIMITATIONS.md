# Limitations

Read this before quoting any number from Diyo.

In short: Diyo reads clear lists very well (every name right on 120
made-up wall-photo rows; 88% of real handwritten English names in capitals
exact) and is built so that weaker readings never reach a family unchecked.
Every reading is a draft, a volunteer confirms each row against the photo,
an optional second reader flags names it reads differently, and Tibetan goes
to a person. Messy handwritten Nepali is read about half right on our hardest
public test lines, and namesakes still raise a possible match in about 1 in 5
searches for people on no list. All numbers and their caveats are below.

## It is a demo, not a service

* **Every person, list and photo is synthetic.** Our generator script
  invents the names, ages and places and renders each list in printed and
  handwriting-style fonts (see [`dataset/README.md`](../dataset/README.md)).
  No real victims' names or records have been used.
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
  `app/extract.py`; it runs only when an API key is set. The reading tests
  below were run outside the app, with the caveats given there.

## Reading photos (OCR)

We ran two kinds of reading test. Neither went through the app's own API
call (see caveat 1), so treat every number here as an estimate of what the
app would do, not a measurement of it.

### Real handwriting on public datasets

We scored real handwritten images from public, labelled research datasets
against each dataset's own labels. Each sample was drawn at random with a
fixed seed, and the readings were written down before the labels were
opened. The images are not in this repository: several datasets state no
license and some are for research use only.

| Script | What was read | n | Read exactly | Within 1 character | Character error | Tesseract: exact / character error |
|---|---|---|---|---|---|---|
| Nepali (Devanagari) | handwritten lines, phone photos of notebooks and forms | 44 lines | 14% of lines, 47% of words | 20% of lines | about 30% | 0% / 84% |
| Hindi (Devanagari) | handwritten words (IIIT-INDIC-HW-WORDS) | 40 | 58% | 80% | 13% | 2% / 82% |
| Tamil | handwritten words (IIIT-INDIC-HW-WORDS) | 40 | 78% | 88% | 7% | 5% / 70% |
| English | handwritten names in capitals on paper forms | 40 | 88% | 98% | 2% | 18% / 69% |
| English | handwritten words (IAM) | 32 | 88% | 100% | 3% | 16% / 74% |
| Chinese | handwritten sentence lines (CASIA-HWDB2) | 40 lines | 48% | 68% | 8% | 0% / 84% |
| Chinese | three random handwritten characters, as a stand-in for names (CASIA-HWDB1.0) | 40 | 40% | 82% | 28% | 0% / 98% |
| Telugu | **printed** book lines, not handwriting | 40 lines | 68% | 85% | 2% | 35% / 5% |
| Tibetan | handwritten cursive lines | 42 lines | 0% | 0% | 97% | 0% / 94% |
| Telugu | handwritten words | 6 | too few to quote | | | |

What this means for Diyo:

* **Nepali, the language that matters most here, is the hardest of the
  scripts that work.** About half the words on real Nepali handwriting were
  read correctly. The Nepali dataset's own labels are often wrong, so the
  true figure is probably somewhat better, but we did not re-label it
  ourselves. Details: [`eval/RESULTS.md`](../eval/RESULTS.md).
* **Stricter reading instructions did not make Nepali more accurate.** On 22
  held-out lines the character error went from 21% to 33%. What they did
  change is that wrong words are now mostly marked unclear: 3 of 37 unmarked
  words were wrong, against 22 of 62 before, and 17 of the 22 words marked
  unclear were indeed wrong. Those instructions are in `app/extract.py`.
* **The model can swap or invent names.** It turned an unusual spelling into
  a more common word, read one capital as a similar one (JADE as SADE), wrote
  the Sherpa name Sonam and the name Gopal where neither was on the page, and
  on Chinese once wrote 某 ("so-and-so") for a name it could not read and
  added a name that was not there. This is why a volunteer checks every row
  against its crop of the photo, why fields marked unclear are highlighted,
  and why matching allows a one-character difference.
* **Diyo does not read Tibetan.** The model produced fluent-looking Tibetan
  that was almost entirely made up, which a non-reader could not spot. A
  Tibetan list must be typed in by a person who reads Tibetan. The app does
  not yet detect Tibetan on its own, so the volunteer has to know this.
* **Telugu handwriting is untested.** The public Telugu handwriting sets were
  hosted where we could not download them; 6 words is an anecdote, not a
  result.
* **Bikram Sambat dates and digits are easy to misread** (2079 read for 2063).
  The app marks impossible ages and years as unclear, but a plausible wrong
  digit still gets through.

### Made-up wall photos

Full results and method: [`eval/RESULTS.md`](../eval/RESULTS.md). These are
invented lists rendered to look like phone photos of wall lists, with
handwriting fonts.

| Engine | Test set | Rows | Names read exactly | Ages right |
|---|---|---|---|---|
| Vision model | ordinary wall photos | 120 | 100% | 100% |
| Vision model | very poor photos | 48 | 94% | 71% |
| Tesseract 5 (offline) | ordinary wall photos | 120 | 34% | n/a |
| Tesseract 5 (offline) | very poor photos | 48 | 0% | n/a |

These numbers are far higher than the real-handwriting ones above. Quote the
real-handwriting numbers, not these.

### Caveats for both tests

1. **Not the app pipeline.** We had no API key during testing, so the same
   model family the app uses read each image directly, without the answer
   key, rather than through `app/extract.py`, its prompt and its parsing. With
   a key, `eval/run_vision.py` scores the app's own pipeline; we have not run
   it yet.
2. **Clean words are easier than wall photos.** Most public samples are neat,
   cropped single words or lines. Real wall lists add tilt, glare, columns,
   crossed-out rows, overlapping sheets and the risk of putting a value in the
   wrong row. Only the Nepali set comes close to a phone photo of paper.
3. **Dictionary words are easier than names.** Most public samples are
   ordinary words, where the model can lean on its knowledge of the language.
   Names, especially rare ones, get no such help.
4. **Small samples.** 40 items gives roughly plus or minus 15 percentage
   points on an exact-match rate.
5. **Noisy labels.** Some dataset labels are wrong (clearly so for Nepali,
   and probably for two of the English names). We did not correct them, so they count
   against the model.
6. **No name lists.** We found no public, labelled set of handwritten Nepali
   name lists (name, age, village in rows), which is what Diyo reads.
7. **Ages are the weakest field** in poor photos (digits such as १/९ and ३/५
   blur together). The matcher therefore treats age as a loose hint.
8. **Without an API key, the vision model does not read new photos.** In demo
   mode (the default) they are refused; with `DEMO_MODE=0` they fall back to
   Tesseract, which scored far lower on every test. Disaster areas often have
   neither internet nor a key; offline capture with later reading is not
   built.

### Second reader (optional, off in the public demo)

A site can add Google Cloud Vision as a second reader (`GOOGLE_VISION_API_KEY`
plus a separate `SECOND_READER_CODE`). When a volunteer sends that code with a
new photo, Vision reads the photo too. For each row, if the name the first
reader gave is not found in Vision's text for that row, the row says so and
the name is marked unclear for the volunteer.

What it does not do:

- It never changes a reading or picks the "better" one. It only adds a flag.
  The volunteer still checks every row.
- Agreement is not proof. Both readers can make the same mistake, and a
  name that both "correct" to a common name will pass.
- It is not used for the stored demo lists, in the keyless public demo, for
  anyone without the second reader code, or once its daily (default 50) or
  monthly (default 500) call limit is reached. The counts are kept on the
  server's disk, so a free host that wipes its disk on restart also resets
  them; a quota set in the Google Cloud console is the limit that holds.
- Without a box for a row, it only checks that the name appears somewhere in
  the photo's text, which is a much weaker check.
- Tested on the same 44 real handwritten Nepali lines as the table above
  (public dataset, noisy labels, 191 words). Google Vision read about as well
  as the vision model, not better: character error 35% vs 30%, words found
  51% vs 47%, whole lines exact 5 vs 6. Used as a check on the vision model's
  words, a disagreement pointed at a wrong word 38 times and at a right word
  5 times (88% of flags were real), but it caught only half (38 of 74) of the
  wrong words. Both readers made some of the same mistakes, for example both
  read the same wrong first name on one line. 44 lines is a small sample, and
  it has not been tested on real wall lists.

## Matching

Run `python eval/match_eval.py` (made-up searches in `dataset/data/queries.csv`
against 375 made-up rows on 12 lists):

A possible match reaches alert level only if, besides a similar name, at
least one other detail the searcher gave agrees with the list (age within 7
years or home area similar; sex counts only when neither can be compared),
and nothing clearly disagrees (age more than 15 years off, a different sex,
a typed name part with no partner on the list such as a different given
name with the same family name, or age and home area both loosely off).

| Measure | Before this rule (earlier demo data) | Now (earlier demo data) | Now (current demo data) | Now, on 8 fresh made-up datasets |
|---|---|---|---|---|
| Searches for a listed person where that person ranks first | 89 of 91 (98%) | 89 of 91 (98%) | 87 of 91 (96%) | 707 of 728 (97%) |
| ... where that person reaches alert level | 90 of 91 (99%) | 90 of 91 (99%) | 91 of 91 (100%) | 720 of 728 (99%) |
| Searches for someone on no list with a false alarm (alert-level match) | 16 of 20 (80%) | 8 of 20 (40%) | 4 of 20 (20%) | 28 of 160 (18%) |
| ... where the false alarm is "strong" | 7 of 20 (35%) | 5 of 20 (25%) | 3 of 20 (15%) | 20 of 160 (13%) |

The demo data was rebuilt when the demo story changed to a Nepali family
(see [dataset/README.md](../dataset/README.md)). The matcher did not change;
the searches did, because the generator draws a new set. The drop from 8 to
4 false alarms comes from the new searches, not from a better matcher, and
the fresh-dataset column is the fairer guide. Before the rule, the fresh
datasets (older version of the generator) gave 726 of 728 at alert level
and 122 of 160 false alarms. The fresh datasets come from the same
generator with seeds 11 to 18 (`python dataset/scripts/make_dataset.py
/tmp/d11 11`, then `python eval/match_eval.py /tmp/d11`). The rule was
tuned while looking at the main set and seeds 11 to 13; we then checked
seeds 14 to 18, saw three spelling cases it wrongly held back
(Poudel/पौड्याल, Singh/सिंह), and fixed those. So no set is fully unseen.

**False alarms are still common.** About 1 in 5 searches for
someone on no list still get an alert, almost always a true namesake: same
given and family name, similar age, same sex, and often the same district.
No matcher can tell those apart from names and ages alone, which is why
every match says "possible match, confirm in person", why the check
question comes before any reveal, and why the app never says anyone is
dead.

**What the rule costs, and why the numbers flatter it:**

* **Ages.** In the made-up data a listed person's age on a list is never
  more than 7 years from the age the family gives, so holding back matches
  more than 15 years off costs nothing here. On real lists ages are guesses
  and digits are misread (१/९, ३/५), so some right people will be held
  back. A family that gets no alert can still ask at a desk.
* **A different given name with the same family name is held back.** This
  stops "Pasang Tamang" alerting on "Dipak Tamang", but a nickname, or a
  different name at home, also gets held back. Abbreviated family names
  (KC for Khatri Chhetri) are not understood.
* **Home area is only a loose signal.** Place text is too varied (a ward on
  one list, only the state on another, Madras for Chennai) to count as a
  clear conflict, so a namesake from another district is held back only
  when the age is also off. A few common short forms (Trichy, Madras,
  Banaras) are known; most are not.
* The searches and the lists come from the same generator, so real-world
  spelling drift may be worse than what we modelled.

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
* A search needs at least two name parts, so a family name alone ("Tamang")
  cannot be used to list everyone who shares it. When a list gives a ward
  number, the home-area answer must include it. When a list gives only the
  district, the district is accepted, and in a disaster centred on one
  district that is easy to guess: the gate is weakest on exactly those rows.
* Rate limits trust the address the host's proxy reports. The server accepts
  forwarded-address headers from any source, so a determined person can spread
  searches across made-up addresses. The per-person lock above still holds.
* The rule that every row is checked against the photo is enforced by the
  volunteer screen, not by the server.
* In the demo, only the two lists not yet published can be opened as whole
  photos (to try the volunteer screen). Published lists are shown only as one
  row, after the check.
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
offline capture, reading Tibetan, and real deployment. It has not been tested
on real handwritten name lists, only on the public handwriting samples above.
