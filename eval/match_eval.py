"""Score the cross-script matcher on the made-up family searches.

Each search in dataset/data/queries.csv has a known answer: the person it should find
(91 searches) or no one (20 searches for people on no list). Every search is
scored against every row in seed/src/records.csv (375 rows on 12 lists).

Run from the repo root: python eval/match_eval.py

To test on fresh made-up data the matcher was not tuned on, make a dataset
with another seed and pass its folder:
    python dataset/scripts/make_dataset.py /tmp/d11 11
    python eval/match_eval.py /tmp/d11
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.match import score, THRESHOLD  # noqa: E402

if len(sys.argv) > 1:
    DATA = Path(sys.argv[1])
    RECORDS, QUERIES = DATA / "records.csv", DATA / "queries.csv"
else:
    RECORDS, QUERIES = ROOT / "seed/src/records.csv", ROOT / "dataset/data/queries.csv"
records = list(csv.DictReader(open(RECORDS, encoding="utf-8")))
queries = list(csv.DictReader(open(QUERIES, encoding="utf-8")))

top1 = top3 = listed = above = 0
none_ok = none_total = none_strong = 0
misses = []
for q in queries:
    age = ""
    if q["age_min"] and q["age_max"]:
        age = str((int(q["age_min"]) + int(q["age_max"])) // 2)
    search = {"name": q["query_name"], "age": age, "sex": q["sex"], "place": q["home"]}
    scored = []
    for r in records:
        if not r["name_as_written"].strip():
            continue
        rec = {"name": r["name_as_written"], "age": r["age_as_written"],
               "sex": r["sex_as_written"], "place": r["address_as_written"]}
        s, _ = score(search, rec)
        scored.append((s, r["person_id"]))
    scored.sort(reverse=True)
    if q["expected_person_id"]:
        listed += 1
        people = []
        for s, pid in scored:
            if pid not in people:
                people.append(pid)
            if len(people) == 3:
                break
        if people and people[0] == q["expected_person_id"]:
            top1 += 1
        else:
            misses.append(q["query_id"])
        if q["expected_person_id"] in people:
            top3 += 1
        if any(s >= THRESHOLD and pid == q["expected_person_id"] for s, pid in scored):
            above += 1
    else:
        none_total += 1
        if not scored or scored[0][0] < THRESHOLD:
            none_ok += 1
        if scored and scored[0][0] >= 0.85:
            none_strong += 1

print(f"Searches for listed people: {listed}")
print(f"  right person ranked first:      {top1} ({top1 / listed:.0%})")
print(f"  right person in top three:      {top3} ({top3 / listed:.0%})")
print(f"  right person above alert level: {above} ({above / listed:.0%})")
print(f"Searches for people on no list: {none_total}")
print(f"  correctly no alert-level match: {none_ok} ({none_ok / none_total:.0%})")
print(f"  got a 'strong' (>= 0.85) match:  {none_strong} ({none_strong / none_total:.0%})")
print("Missed at rank 1:", " ".join(misses))
