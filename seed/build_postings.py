"""Build seed/postings.json and seed/watches.json from seed/boxes.json and the
source tables. Run after build_seed.py:  python seed/build_postings.py
"""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
lists = {r["list_id"]: r for r in csv.DictReader(open(HERE / "src/lists.csv", encoding="utf-8"))}
boxes = json.load(open(HERE / "boxes.json", encoding="utf-8"))

# column order of the cells recorded per image -> contract 3.1 row fields
COLS = {
    "L01": ["row_no", "name", "age", "sex", "place", "note"],
    "L02": ["row_no", "sex", "age", "note", "place"],
    "L03": ["row_no", "name", "age", "sex", "place"],
    "L04": ["row_no", "name", "age", "sex", "place", "note"],
    "L05": ["row_no", "name", "age", "sex", "place"],
    "L06": ["row_no", "name", "age", "sex", "place", "note"],
    "L07": ["row_no", "name", "age", "sex", "place"],
    "L08": ["row_no", "name", "age", "sex", "place", "note"],
}
TYPE = {"injured": "injured", "rescued": "rescued", "missing": "missing",
        "unidentified_body": "unidentified", "declaration_notice": "missing"}
LIVE = {"L04", "L05"}  # scanned live in the demo video: not published at start
LIST_DATE = {"L03": "29-AUG-2026"}


def main():
    out = []
    for lid, l in lists.items():
        if not l["image"]:
            continue
        b = boxes[l["image"]]
        data = (HERE / "img" / l["image"]).read_bytes()
        rows = []
        for cells, box, quad in zip(b["cells"], b["boxes"], b["quads"]):
            row = {"row_no": "", "name": "", "age": "", "sex": "", "place": "", "note": ""}
            for k, v in zip(COLS[lid], cells):
                row[k] = v
            row["box"] = box
            row["quad"] = quad
            row["unclear"] = ["age"] if "~" in row["age"] else []
            rows.append(row)
        ext = {"engine": "cache", "model": None, "image_w": b["w"], "image_h": b["h"], "title": b["title"],
               "list_date": LIST_DATE.get(lid, l["date"]), "rows": rows, "warnings": []}
        p = {"file": "seed/img/" + l["image"], "sha256": hashlib.sha256(data).hexdigest(),
             "site": l["site"], "list_type": TYPE[l["list_type"]], "photo_date": l["date"],
             "publish": lid not in LIVE, "list_id": lid, "style": l["style"], "extraction": ext}
        if l["list_type"] == "declaration_notice":
            p["notice"] = "declaration"
        out.append(p)
    (HERE / "postings.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    watches = [
        {"token": "w_demo_selvam", "note": "daughter of K. Selvam (63, Tiruchirappalli); fires when L05 is published",
         "search": {"name": "செல்வம்", "age": "62", "sex": "M", "place": "Tiruchirappalli"}, "contact": None},
        {"token": "w_demo_ramesh", "note": "family of Pothula Ramesh Rao (69, Hyderabad); fires when L04 is published",
         "search": {"name": "Pothula Ramesh Rao", "age": "70", "sex": "M", "place": "Hyderabad"}, "contact": None},
    ]
    (HERE / "watches.json").write_text(json.dumps(watches, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(out), "postings,", sum(len(p["extraction"]["rows"]) for p in out), "rows")


if __name__ == "__main__":
    main()
