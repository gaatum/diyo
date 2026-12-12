# Sources

All sources are in English except [5], which we read in Kantipur's own English translation of a Nepali article; its English title is given. All were opened on 12 Dec 2026.

## The flood, the declaration and the numbers

1. Wikipedia, "2026 Nepal–Tibet floods" (background and dates). https://en.wikipedia.org/wiki/2026_Nepal%E2%80%93Tibet_floods
2. The Annapurna Express, 2 Dec 2026: government declares 3,915 missing people dead (3,292 Nepalis from 48 districts, 623 foreigners from 19 countries) under the Ordinance to Amend Some Nepal Acts Related to Disasters, 2083. https://theannapurnaexpress.com/story/69266/
3. Malay Mail (AFP), 3 Dec 2026, "Nepal declares 3,915 missing dead after August glacier flood": 1,451 bodies recovered, 112 formally identified; disaster chief: "the toll is not a clear addition as there might be an overlap"; number still missing "not immediately clear". https://www.malaymail.com/news/world/2026/12/03/nepal-declares-3915-missing-dead-after-august-glacier-flood-54-of-them-malaysians/245766
4. Onlinekhabar English, 8 Nov 2026: NDRRMA data: 1,457 dead, 5,285 reported missing; verified details published for 2,294 people from 32 districts. https://english.onlinekhabar.com/ndrrma-details-missing-bhotekoshi-floods.html
5. Kantipur (ekantipur.com), 8 Oct 2026, Nepali original read in Kantipur's English translation: "Bagmati government's preliminary report on damage caused by the Bhotekoshi flood: 1,455 dead, 5,285 missing". https://ekantipur.com/news/2026/10/08/en/179145471290229291.html
6. The Kathmandu Post, 15 Oct 2026 (updated 7 Nov): NDRRMA says over 5,200 remain missing; ward-level verification with a 3-day public objection window. https://kathmandupost.com/national/2026/10/15/how-will-nepal-verify-those-missing-after-the-bhotekoshi-floods
7. The Kathmandu Post, 27 Aug 2026: families search army camps and hospitals; lists and photos on hospital walls. https://kathmandupost.com/national/2026/08/27/from-army-camps-to-hospitals-families-desperately-search-for-missing-members
8. The Kathmandu Post, 31 Aug 2026: families fan out to hospitals and morgues in Kathmandu, Bharatpur, Pokhara, Gaindakot, Nawalpur, Kapilvastu and Lumbini; photos of 102 unidentified bodies in Pokhara. https://kathmandupost.com/national/2026/08/31/in-search-of-the-missing-families-fan-out-across-nepal-after-bhotekoshi-flood
9. The New Arab, 8 Sep 2026: "I have no idea who prepared the list, what it represents or whether being on it means my brother is missing or dead." https://www.newarab.com/features/families-still-searching-after-nepals-deadly-flood
10. ThePrint (PTI), 26 Aug 2026: 37 of 57 tourists from Tamil Nadu unaccounted for; state helplines opened. https://theprint.in/india/nepal-floods-37-tourists-from-tamil-nadu-77-isha-foundation-members-among-those-missing/3025952/
11. Siasat, 2 Sep 2026: Telangana and Andhra Pradesh pilgrims missing. https://www.siasat.com/nepal-floods-telangana-andhra-pilgrims-missing-kin-await-word-3535061/amp/
12. Nepalnews, 23 Sep 2026, "Buried under debris, erased from the record": 5,745 formally missing at that date, 12,678 unverified portal filings, registers at Timure and Syabrubesi destroyed. https://english.nepalnews.com/s/feature/buried-under-debris-erased-from-the-record/
## The same problem elsewhere

13. Google crisis response, record of the 2011 Great East Japan Earthquake, chapter 7: about 5,000 volunteers typed photographed shelter lists after OCR failed. https://www.google.org/crisisresponse/kiroku311/chapter_07.pdf
14. NPR, 28 Apr 2023: Turkey quake survivors file missing-person reports and search for months. https://www.npr.org/2023/04/28/1172684273/quake-survivors-in-turkey-line-up-to-file-damage-claims-missing-person-reports
15. Reuters via Khaleej Times, 2023: Derna families still search, poring over photos of recovered bodies. https://www.khaleejtimes.com/world/mena/in-libyas-devastated-derna-families-still-search-for-the-missing

## Supporting detail

16. Can OCR-VLMs read Devanagari? (arXiv 2606.29213): printed Devanagari character error rates for current models. https://arxiv.org/pdf/2606.29213
17. People Finder Interchange Format (PFIF), the open exchange format used by person-finder tools. https://en.wikipedia.org/wiki/People_Finder_Interchange_Format

## Others working on this

See [RELATED_WORK.md](RELATED_WORK.md).

## Our own tests

* Photo reading: [`eval/RESULTS.md`](../eval/RESULTS.md) (168 made-up rows rendered as wall photos; handwriting fonts, not real handwriting).
* Matching: [LIMITATIONS.md](LIMITATIONS.md) and `eval/match_eval.py` (111 made-up searches).
* Made-up dataset and how its spelling drift was modelled: [`dataset/README.md`](../dataset/README.md).
