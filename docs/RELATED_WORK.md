# Related work

We looked for other people working on this problem on 12 Dec 2026. Many
groups collect lists of the missing; few reconcile them across spellings and
scripts. As far as we could find, none of them turns a photo of a posted
paper list into searchable records or explains each match for a person to
confirm, which is the step Diyo covers. Diyo is meant to sit in front of
these tools, not to replace them. Numbers in square brackets refer to
[SOURCES.md](SOURCES.md).

| Project | What it does | How Diyo differs |
|---|---|---|
| [Khoj](https://github.com/aman-singh01/khoj-nepal-floods) ([live](https://khoj-nepal-floods.vercel.app)) | Missing-persons finder for the Nepal floods; imports a community registry; PFIF exchange | Khoj searches records that are already typed. Its README lists Devanagari/Latin transliteration and alerts as roadmap items and describes no photo-of-list intake. Diyo reads photos of lists, matches across four scripts and alerts saved searches. Diyo could export to Khoj via PFIF. |
| [Central Missing-Person Resolution](https://github.com/mayhem82/central-missing-person-resolution) | Reconciles source records into people ("a record is not a person") | Assumes the records are already digital; English and Nepali only. Diyo produces the digital records it would reconcile, including Tamil and Telugu. |
| [rasuwa-flood-finder](https://github.com/india-nepal-petition/rasuwa-flood-finder) | Flood finder, active on 12 Dec 2026 | Its README was empty, so we could not check its features. We do not claim it lacks anything. |
| [MILAN](https://github.com/devbytarun/MILAN) | Unifies missing reports, rescue manifests and hospital triage; offline queue; English and Hindi | Names paper notebooks as the problem, but its README describes no photo or OCR intake. |
| [rasuwaflood.org](https://github.com/apilkc/rasuwaflood) | Source-based public record of the flood (news archive) | Not a person search. |
| [ICRC Family Links](https://familylinks.icrc.org/) (including Trace the Face) | The official Restoring Family Links service | Families post their own case; it does not ingest lists posted at sites. A real Diyo deployment would need to run under a partner like this, not alongside it. |
| Nepal Red Cross Society | Official tracing partner of the ICRC in Nepal; tracing desks in five districts and 1,006 tracing requests by 13 Sep 2026 [31] | Case by case and staff-driven. It is the partner a real deployment would need; Diyo already sends every child's record to the Red Cross or police desk instead of showing it. |
| Setu Rapid app and ward verification (Government of Nepal, 2026) | Official registration of the missing, published lists, death declarations [24][30] | The number of forms may not be the real number of missing people, because of duplicate submissions [24]; verification ran district by district for more than three months [23]. Diyo does not replace it; it could read the posted ward notices. |
| Khozi, using FaceTagr face matching ([Kathmandu Post, 9 Sep 2026](https://kathmandupost.com/national/2026/09/09/an-algorithm-is-trying-to-put-names-to-nepal-s-flood-dead)) | Compares photos of the flood dead with photos families register, to put names to bodies | Works on faces of the dead, not on posted lists of the living. It answers a different question (who is this body?) and the two could point to each other: a Diyo match on a morgue list and a Khozi face match on the same person support each other. |
| Nepal Tourism Board and embassy lists (2026) | Lists of foreigners built from tour company and embassy records [37][6] | Separate lists in separate places; no shared matching. |
| Volunteer portals (2026), for example [Flood Nepal](https://flood-nepal.rabigorkhali.com.np/) and a portal described in the Kathmandu Post [35] | Fast public trackers; the second aggregates official and news sources and began as a Google Form | No stated matching method; Flood Nepal lists one person as "Bibek / Vivek" by hand [36]. Some publish names openly. |
| [ICRC Familylinks ANSWERS](https://www.icrc.org/en/document/nepal-icrc-introduces-new-app-help-reconnect-families) (2015) | Case-management app for Red Cross staff, first used after the 2015 Nepal earthquake [41] | Tracks cases; the ICRC page does not describe matching across outside lists. Staff-only by design. |
| DNA identification (2026) | Over 2,000 relatives sampled by late September [22] | Only for the dead; only 112 bodies handed over in a month [22]. |

Earlier work we learned from:

* **Google Person Finder and PFIF** (Haiti 2010, Japan 2011, Nepal 2015): a
  public registry and the open exchange format for missing-person records
  ([PFIF](https://en.wikipedia.org/wiki/People_Finder_Interchange_Format)).
  PFIF shares records but does not decide who is the same person, and each
  Person Finder repository was taken down months after its crisis [43]. In
  Haiti, news sites each ran their own database, and "each site is a silo"
  [45]. A real Diyo deployment needs a home inside an organisation that stays,
  not a hackathon server.
* **Japan 2011 Person Finder**: about 670,000 records; volunteers typed
  about 140,000 shelter-list records and engineers wrote scripts to catch
  duplicates, while kana name readings broke search between services [44].
* **NLM Lost Person Finder** (Haiti 2010): a research registry with face
  matching; its authors note missing or faulty location data [47].
* **Facebook Safety Check**: people mark themselves safe; it says nothing
  about the injured, the dead, or people without signal [46].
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

Research on the 2026 tools and earlier disasters by Sai Giridhar Chitturi.
