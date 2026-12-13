# Demo video script

Target 1:56, hard stop 2:00 (judges stop watching at 2:00). English narration over screen recording, no faces. Public link (YouTube unlisted or public, or Loom with public view).

The research comes first because it carries the most weight: scenes 1 and 2 make the sourced case that the problem matters before the app appears, and scene 8 shows who else works on it. Bracketed numbers refer to [SOURCES.md](SOURCES.md).

Narration is about 257 spoken words, about 1:47 at a calm 145 words a minute. If a read-through runs past 1:58, first drop the scene 6 voice line (the caption says it), then shorten the list images in scene 2.

The story follows the 26 August 2026 Bhotekoshi flood in Rasuwa. Everyone in it is made up: Pema (daughter) and her father Chhiring Tamang, 58, from Rasuwa. She spells his name "Tsering" in English letters; Nepali lists write it छिरिङ or छिरीङ. In October he is on the ward's notice of people to be sent for the death declaration (L08, row 5). On 31 August he had been written down by hand on a relief-camp arrivals list that nobody typed up (L05, row 10).

## Before you record (15 minutes)

1. **Warm the site.** Open https://diyo.onrender.com/api/stats about two minutes before recording. The free server sleeps after about 15 idle minutes and the first visit can take 30 to 60 seconds. Reload until it answers.
2. **Check it is in the fresh state.** /api/stats must say `{"postings":6,"records":88,"sites":6}`. If it says 7 postings, L05 is already published (from a rehearsal) and the alert will not fire again. Reset it: in the Render dashboard, open the diyo service and use Manual Deploy > "Restart service" (or "Deploy latest commit"), wait until /api/stats shows 6 again.
3. **Mind the rate limit.** 30 searches an hour per visitor address. Rehearse at most twice, then reset as in step 2.
4. **Browser.** Desktop Chrome, a clean window (no bookmarks bar, no other tabs), window about 1280 x 800, page zoom 125%. Desktop width matters: on a phone the one-row crop is a thin strip that is hard to read.
5. **Have the search ready**: `Tsering Tamang`, age `58`, Male. It is typed in English letters, so nothing needs pasting.
6. **Make the four cards** (Google Slides or Canva, 16:9, plain dark text on white, big type). Text is in the scenes below.
7. **Recorder.** OBS, Loom, or the Windows Game Bar (Win + Alt + R). Record the screen first, then record the narration separately and lay it over the video. Speed up slow parts (ticking 12 rows) in the editor; do not rush the voice.

## Scenes

| # | Time | On screen (URL and clicks) | Narration |
|---|---|---|---|
| 1 | 0:00–0:17 | **Card A**: the headline as a screenshot of Seoul Economic Daily (from Xinhua), 3 Dec 2026, "Nepal declares 3,915 flood missing dead", with the source visible. (Avoid the Malay Mail headline: it says "glacier flood", which the science does not support.) Do not show any real person's face or name from news photos. Then **Card B**: "3,915 declared dead (announced 2 Dec)  ·  1,451 bodies recovered, 112 named  ·  5,285 reported missing (NDRRMA, 26 Sep), which may include duplicates and rescued people  ·  verified details for only 2,294 by 8 Nov" | "In early December, Nepal declared 3,915 flood-missing people dead. That was the last big headline. But only 112 of 1,451 recovered bodies have names." |
| 2 | 0:17–0:39 | **The research beat.** A card "2,294 of 5,285 missing reports had verified details by 8 November (NDRRMA warns the 5,285 may include duplicates, rescued people and unidentified bodies)", then a card "Why the lists never add up": families searched hospital by hospital in at least six districts [8]; the same person registered at home and again in Rasuwa or Nuwakot [28]; 19 of 82 reported missing from Kailali back in touch within three days [29]; relief of Rs 200,000 per death waited on verified lists [23]. Then the made-up list images `L04`, `L05` and `L08` (zoom on row 5 "छिरिङ तामाङ ५८ ... छोरी"), caption "Made-up lists we generated for this demo" | "Our research found why. By November, only 2,294 of 5,285 missing reports were verified, and the count may include duplicates and people already rescued. Relief payments waited on those lists. And the answers sit on paper lists taped to walls." |
| 3 | 0:39–0:51 | https://diyo.onrender.com/ , tap **Search for someone** (or open https://diyo.onrender.com/search.html directly). Type `Tsering Tamang` into Name, Age `58`, Sex Male, tap **Search**. One possible match appears, with "Why this matched" lines including "compared across scripts (Latin to Devanagari)". The 24-year-old "TSERING TAMANG" from Nuwakot, typed with exactly her spelling, is held back because his age is far off. Tap **Watch for new lists**, then **Open my watch page**, and copy the private link into your text file | "Pema's father, Chhiring Tamang, is on the ward's death-declaration list. She types the spelling she knows: Tsering. A younger namesake is held back. She saves the search." |
| 4 | 0:51–1:04 | Click **Volunteer** in the menu (/scan.html). Volunteer code `demo`. Tap **Use sample list L05**, then **Read list**. Twelve rows appear, each beside its crop of the photo; pause on row 10 "छिरीङ तामाङ्ग ६० पु रसुवा". Tick **Checked against photo** on all 12 rows (speed this up 3x in editing), tap **Publish**. Hold on "12 records published. 2 family searches now have an alert." **Caption for the whole scene (required for honesty):** "Public demo: the reading of this sample list is pre-stored. With an API key, a vision model reads new photos." | "A camp list, handwritten on 31 August, was never typed up. A vision model drafts each row, and a volunteer confirms every row against the photo." |
| 5 | 1:04–1:20 | Open Pema's private watch link (backup: https://diyo.onrender.com/watch.html#w_demo_tsering). A new **Strong possible match**, with "compared across scripts (Latin to Devanagari)" under Why this matched. Tap **See where**. Type `Rasuwa`, submit. The reveal shows the one-row crop from the photo ("छिरीङ तामाङ्ग ६०"), the site, the photo date (31 Aug 2026), the kind of list (people who were rescued) and "This is a possible match, not a confirmation" with where to ask. Zoom in on the crop in editing | "Her page shows a new possible match, in another script. First it asks something only family would know: his home. Then it shows just that one line, and where to ask. It never says alive or dead." |
| 6 | 1:20–1:25 | Back to https://diyo.onrender.com/search.html . Search `Sonam Ghale`, age `12`, Male. Each match shows "This may be a child. For their safety, details are shared only through the Red Cross or police desk. Give them reference ..." and no details. Caption: "No browsing. No bulk export." | "Children's records are never shown, and nobody can browse lists." |
| 7 | 1:25–1:40 | **Card C, "What we measured"**: "Clear writing reads very well: 88% of handwritten English names and 78% of Tamil words exact (public samples, read outside the app) · Messy Nepali, our hardest test: about half the words exact, so a volunteer confirms every row · Right person first in 87 of 91 test searches; 4 of 20 searches for people on no list still showed a namesake · Handwritten Tibetan goes to a person who reads it · All people and lists are synthetic, made by our script · Nepali not yet checked by a native speaker · No humanitarian partner yet" | "We tested it on public handwriting. Clear names read very well: 88% exactly. Messy Nepali, our hardest test, came out about half right, which is why a volunteer confirms every row. Everything here is synthetic, and the right person came first in 87 of 91 test searches." |
| 8 | 1:40–1:54 | **Card D, "Others working on this"**: Government app and ward lists · Nepal Red Cross tracing desks · ICRC Family Links (collect and trace) · Khoj · MILAN · rasuwa-flood-finder · Central Missing-Person Resolution (search typed records) · rasuwaflood.org (news archive). Bottom line: "Many collect lists. Few reconcile them across scripts. Diyo: paper lists into checked records" | "Many groups collect lists: a government app, Red Cross desks, volunteer tools like Khoj and MILAN. Few reconcile names across scripts, and none we found reads the paper. Diyo is that missing step." |
| 9 | 1:54–1:58 | End card, no voice: "Diyo · github.com/gaatum/diyo · diyo.onrender.com (volunteer code: demo) · All data is made up" | (silence) |

Why scene 4 needs the caption: the public demo has no API key, so "Read list" on L05 returns a reading stored with the sample (built from the generator's own row data), not a live model reading. The narration describes how Diyo works; the caption says what this recording shows. The real reading path was tested separately: see [LIMITATIONS.md](LIMITATIONS.md).


## Recording checklist

- [ ] /api/stats shows 6 postings right before you start.
- [ ] Browser at desktop width, 125% zoom, no personal tabs, bookmarks or notifications visible (turn on Do Not Disturb).
- [ ] Scene 3: one result visible; "Watch for new lists" saved; private link copied.
- [ ] Scene 4: caption about the pre-stored reading is on screen; row 10 visible; all 12 ticked; publish message visible.
- [ ] Scene 5: alert, "Latin to Devanagari" reason, question, "Rasuwa", reveal with crop. This is the scene judges remember; keep it full length.
- [ ] Scene 6: child protection message visible, no name or site shown.
- [ ] The research cards in scenes 1 and 2 show their sources on screen.
- [ ] Cards A to D spelled exactly as above; numbers match the README and [IMPORTANCE.md](IMPORTANCE.md) (3,915 / 1,451 / 112 / 5,285 / 2,294 / 87 of 91 / 4 of 20).
- [ ] Total length under 1:55. Check the exported file, not the editor timeline.
- [ ] Captions burned in or uploaded, at least the scene 4 caption and Card C.
- [ ] Upload, set to Public or Unlisted (anyone with the link), open the link in a private window to confirm it plays without signing in.
- [ ] After recording, restart the Render service so judges see the fresh demo state (L05 unpublished).

## Narration tips

- Read slowly. Say "three thousand nine hundred and fifteen" in full; do not rush numbers.
- Pronounce "Diyo" as DEE-yo, "Chhiring" as CHHI-ring, "Tsering" as TSEH-ring, "Tamang" as TAH-mahng, "Rasuwa" as RAH-soo-wah, "Pema" as PEH-ma.
- Record in a small room with soft furnishings; a phone voice memo held 20 cm away is fine.
