# Related work

We looked for other people working on this problem on 12 Dec 2026. Several
good projects exist. As far as we could find, none of them turns a photo of
a posted paper list into searchable records, which is the step Diyo covers.
Diyo is meant to sit in front of these tools, not to replace them.

| Project | What it does | How Diyo differs |
|---|---|---|
| [Khoj](https://github.com/aman-singh01/khoj-nepal-floods) ([live](https://khoj-nepal-floods.vercel.app)) | Missing-persons finder for the Nepal floods; imports a community registry; PFIF exchange | Khoj searches records that are already typed. Its README lists Devanagari/Latin transliteration and alerts as roadmap items and describes no photo-of-list intake. Diyo reads photos of lists, matches across four scripts and alerts saved searches. Diyo could export to Khoj via PFIF. |
| [Central Missing-Person Resolution](https://github.com/mayhem82/central-missing-person-resolution) | Reconciles source records into people ("a record is not a person") | Assumes the records are already digital; English and Nepali only. Diyo produces the digital records it would reconcile, including Tamil and Telugu. |
| [rasuwa-flood-finder](https://github.com/india-nepal-petition/rasuwa-flood-finder) | Flood finder, active on 12 Dec 2026 | Its README was empty, so we could not check its features. We do not claim it lacks anything. |
| [MILAN](https://github.com/devbytarun/MILAN) | Unifies missing reports, rescue manifests and hospital triage; offline queue; English and Hindi | Names paper notebooks as the problem, but its README describes no photo or OCR intake. |
| [rasuwaflood.org](https://github.com/apilkc/rasuwaflood) | Source-based public record of the flood (news archive) | Not a person search. |
| [ICRC Family Links](https://familylinks.icrc.org/) (including Trace the Face) | The official Restoring Family Links service | Families post their own case; it does not ingest lists posted at sites. A real Diyo deployment would need to run under a partner like this, not alongside it. |
| Nepal Red Cross Society | Official tracing partner of the ICRC in Nepal | We did not review it in detail. It is the partner a real deployment would need; Diyo already sends every child's record to the Red Cross or police desk instead of showing it. |

Earlier work we learned from:

* **Google Person Finder and PFIF** (Japan 2011, Nepal 2015): the open
  exchange format for missing-person records
  ([PFIF](https://en.wikipedia.org/wiki/People_Finder_Interchange_Format)).
* **Japan 2011 shelter lists**: about 5,000 volunteers typed in photos of
  shelter lists by hand because OCR of the time could not read them
  ([Google 3.11 record, ch. 7](https://www.google.org/crisisresponse/kiroku311/chapter_07.pdf)).
  Diyo keeps the human check but lets one volunteer do it.
* **Face-matching tools** (for example NLM ReUnite / FaceMatch) work from
  photos of people. Diyo works from lists of names and does no face matching.

GitHub searches on 12 Dec 2026 for "missing persons ocr", "shelter list ocr",
"person finder ocr", "evacuee list ocr" and "rasuwa ocr" found no tool that
turns a photo of a posted list into searchable records. Our search may have
missed projects that are private or not on GitHub.
