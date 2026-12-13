"""Build the synthetic demo dataset.

Outputs (in OUT_DIR):
  people.csv   one row per fictional person (ground truth, all four scripts)
  lists.csv    one row per posted list (site, date, type, script, image file)
  records.csv  one row per appearance of a person on a list, written the way
               that list's writer would write it (spelling drift, script, order)
  queries.csv  family searches with the expected answer, for measuring recall

Everything is fictional: names are random combinations of common name
elements, ages and places are random. Run: python make_dataset.py OUT_DIR [SEED]
"""
import csv
import json
import random
import sys
from pathlib import Path

from lexicon import (NP_GIVEN_M, NP_GIVEN_F, NP_SURNAME, TA_GIVEN_M, TA_GIVEN_F,
                     TA_INITIAL, TE_GIVEN_M, TE_GIVEN_F, TE_FAMILY, TE_SUFFIX,
                     HI_GIVEN_M, HI_GIVEN_F, HI_SURNAME, PLACES, STATE_LABEL)

SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 2026  # other seeds make fresh test sets
rng = random.Random(SEED)
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "data")
OUT.mkdir(parents=True, exist_ok=True)

N_PEOPLE = 300
GROUP_SHARE = [("np_local", 0.34), ("np_migrant", 0.30), ("ta", 0.13), ("te", 0.13), ("hi", 0.10)]
NP_LOCAL_DISTRICTS = ["Rasuwa", "Rasuwa", "Rasuwa", "Nuwakot", "Nuwakot"]
TA_PLACES = ["Tiruchirappalli", "Madurai", "Coimbatore", "Salem", "Chennai"]
TE_PLACES = ["Hyderabad", "Vijayawada", "Guntur", "Warangal", "Nellore"]
HI_PLACES = ["Gorakhpur", "Varanasi", "Patna"]
OCCUPATION = {
    "np_local": ["farmer", "shopkeeper", "porter", "student", "hotel worker", "homemaker"],
    "np_migrant": ["hydropower worker", "truck driver", "construction worker", "bus driver", "daily-wage worker"],
    "ta": ["pilgrim"], "te": ["pilgrim"], "hi": ["pilgrim", "trader"],
}
# What happened to each person (ground truth, used only for evaluation)
OUTCOMES = [("rescued", 0.22), ("injured", 0.18), ("dead_identified", 0.08),
            ("unidentified_body", 0.06), ("missing", 0.46)]


def pick(weighted):
    r, acc = rng.random(), 0.0
    for item, w in weighted:
        acc += w
        if r <= acc:
            return item
    return weighted[-1][0]


def wpick(entries):
    """entries: list of (entry, weight, ...)"""
    total = sum(e[1] for e in entries)
    r, acc = rng.uniform(0, total), 0.0
    for e in entries:
        acc += e[1]
        if r <= acc:
            return e
    return entries[-1]


def el(entry):
    """Normalise a lexicon entry to a dict."""
    lat, dev, ta, te = entry
    return {"lat": lat, "dev": dev, "ta": ta, "te": te}


TIBETAN_GIVEN = {"Pemba", "Dorje", "Tashi", "Nima", "Mingmar", "Chhiring", "Sonam", "Karma", "Pasang",
                 "Dolma", "Lhamu", "Pema", "Phurba"}
TIBETAN_SURNAME = {"Tamang", "Ghale", "Gurung", "Lama", "Sherpa"}


def make_person(i, group):
    sex = rng.choice("MF")
    p = {"person_id": f"P{i:03d}", "group": group, "sex": sex}
    if group in ("np_local", "np_migrant"):
        if group == "np_local":
            sur_entry = wpick([e for e in NP_SURNAME if set(e[2]) & {"Rasuwa", "Nuwakot"}])
        else:
            sur_entry = wpick(NP_SURNAME)
        s = el(sur_entry[0])
        givens = NP_GIVEN_M if sex == "M" else NP_GIVEN_F
        tib = [g for g in givens if g[0][0] in TIBETAN_GIVEN]
        gen = [g for g in givens if g[0][0] not in TIBETAN_GIVEN]
        if s["lat"][0] in TIBETAN_SURNAME and rng.random() < 0.6:
            g = el(rng.choice(tib))
        else:
            g = el(rng.choice(gen))
        if group == "np_local":
            home = rng.choice(NP_LOCAL_DISTRICTS)
        else:
            home = rng.choice([d for d in sur_entry[2] if d not in ("Rasuwa",)] or ["Dhading"])
        p["parts"] = [("given", g), ("family", s)]
        p["order"] = "given_family"
    elif group == "ta":
        g = el(rng.choice(TA_GIVEN_M if sex == "M" else TA_GIVEN_F))
        ini = rng.choice(TA_INITIAL)
        s = {"lat": [ini[0]], "dev": [ini[1]], "ta": ini[2], "te": ini[3]}
        home = rng.choice(TA_PLACES)
        p["parts"] = [("initial", s), ("given", g)]
        p["order"] = "initial_given"
    elif group == "te":
        g = el(rng.choice(TE_GIVEN_M if sex == "M" else TE_GIVEN_F))
        f = el(rng.choice(TE_FAMILY))
        p["parts"] = [("family", f), ("given", g)]
        if sex == "M" and rng.random() < 0.5:
            p["parts"].append(("suffix", el(rng.choice(TE_SUFFIX))))
        home = rng.choice(TE_PLACES)
        p["order"] = "family_given"
    else:
        g = el(rng.choice(HI_GIVEN_M if sex == "M" else HI_GIVEN_F))
        s = el(rng.choice(HI_SURNAME))
        p["parts"] = [("given", g), ("family", s)]
        home = rng.choice(HI_PLACES)
        p["order"] = "given_family"
    p["home"] = home
    p["ward"] = rng.randint(1, 9) if PLACES[home][4] == "Nepal" else ""
    p["occupation"] = rng.choice(OCCUPATION[group])
    if p["occupation"] == "student":
        p["age"] = rng.randint(8, 19)
    elif group in ("ta", "te", "hi"):
        p["age"] = rng.choice([rng.randint(12, 17)] if rng.random() < 0.05 else [rng.randint(28, 74)])
    elif group == "np_local" and rng.random() < 0.12:
        p["age"] = rng.randint(3, 17)
    else:
        p["age"] = rng.randint(19, 68)
    p["outcome"] = pick(OUTCOMES)
    return p


def canon(p, script):
    key = {"lat": "lat", "dev": "dev", "ta": "ta", "te": "te"}[script]
    words = []
    for _, part in p["parts"]:
        v = part[key]
        words.append(v[0] if isinstance(v, list) else v)
    return " ".join(words)


people = []
for i in range(1, N_PEOPLE + 1):
    people.append(make_person(i, pick(GROUP_SHARE)))

# ---- Fixed demo characters (overwrite a few rows so the story is stable) ----
def fixed(pid, group, sex, age, parts, order, home, ward, occ, outcome):
    idx = int(pid[1:]) - 1
    people[idx] = {"person_id": pid, "group": group, "sex": sex, "age": age, "parts": parts,
                   "order": order, "home": home, "ward": ward, "occupation": occ, "outcome": outcome}

CHH, TAM = el(NP_GIVEN_M[9]), el(NP_SURNAME[0][0])
# Hero: Chhiring Tamang, 58, from Rasuwa. On the ward's missing list before the
# death declaration; also on a handwritten relief-camp arrivals list from August
# that nobody typed up. His daughter searches in English letters as "Tsering Tamang".
fixed("P001", "np_local", "M", 58, [("given", CHH), ("family", TAM)], "given_family",
      "Rasuwa", 4, "porter", "rescued")
# Near-namesake (hard negative): a 24-year-old Tsering Tamang from Nuwakot.
fixed("P002", "np_local", "M", 24, [("given", CHH), ("family", TAM)], "given_family",
      "Nuwakot", 2, "hydropower worker", "rescued")
# Two "Pasang Tamang" from Rasuwa with different ages (hard negatives for each other).
PAS = el(NP_GIVEN_M[12])
fixed("P003", "np_local", "M", 44, [("given", PAS), ("family", TAM)], "given_family", "Rasuwa", 5, "porter", "missing")
fixed("P004", "np_local", "M", 19, [("given", PAS), ("family", TAM)], "given_family", "Rasuwa", 2, "hotel worker", "injured")
# A child (privacy gate demo): Sonam Ghale, 12, from Rasuwa, on the same camp list.
fixed("P005", "np_local", "M", 12, [("given", el(NP_GIVEN_M[10])), ("family", el(NP_SURNAME[1][0]))], "given_family",
      "Rasuwa", 3, "student", "rescued")

for p in people:
    p["minor"] = p["age"] < 18
    for s in ("lat", "dev", "ta", "te"):
        p["name_" + s] = canon(p, s)

# ---------------- Lists ----------------
LISTS = [
    # id, site, district, date, type, script, style, image, n_rows
    ("L01", "District hospital, injured ward (demo)", "Chitwan", "2026-08-28", "injured", "dev", "printed", "L01_hospital_injured_printed.png", 16),
    ("L02", "Unidentified bodies photo board (demo)", "Kaski", "2026-08-29", "unidentified_body", "dev", "printed", "L02_unidentified_bodies_board.png", 12),
    ("L03", "Army camp rescued register (demo)", "Rasuwa", "2026-08-29", "rescued", "lat", "typed", "L03_rescue_camp_typed.png", 18),
    ("L04", "Teaching hospital admissions (demo)", "Kathmandu", "2026-08-30", "injured", "dev", "printed_angled_photo", "L04_teaching_hospital_angled_photo.jpg", 15),
    ("L05", "Relief camp arrivals (demo)", "Chitwan", "2026-08-31", "rescued", "dev", "handwritten", "L05_relief_camp_handwritten.jpg", 12),
    ("L06", "State helpline, family reports (demo)", "Chennai", "2026-09-01", "missing", "ta", "printed", "L06_tamil_helpline_missing.png", 14),
    ("L07", "Community association, family reports (demo)", "Hyderabad", "2026-09-02", "missing", "te", "handwritten", "L07_telugu_association_handwritten.jpg", 12),
    ("L08", "Ward office: missing list before death declaration, 3-day objection notice (demo)", "Rasuwa", "2026-10-20", "declaration_notice", "dev", "printed", "L08_ward_declaration_notice.png", 16),
    ("L09", "Consular list, nationals unaccounted for (demo)", "Kathmandu", "2026-09-05", "missing", "lat", "data_only", "", 60),
    ("L10", "District office missing register (demo)", "Nuwakot", "2026-09-10", "missing", "dev", "data_only", "", 70),
    ("L11", "District office missing register (demo)", "Rasuwa", "2026-09-12", "missing", "dev", "data_only", "", 90),
    ("L12", "Hospital discharge list (demo)", "Kathmandu", "2026-09-04", "injured", "lat", "data_only", "", 40),
]

# Which outcomes can appear on which list
ELIGIBLE = {
    "L01": lambda p: p["outcome"] in ("injured",),
    "L02": lambda p: p["outcome"] == "unidentified_body",
    "L03": lambda p: p["outcome"] in ("rescued", "injured") and p["group"] != "np_migrant" or p["outcome"] == "rescued",
    "L04": lambda p: p["outcome"] in ("injured",),
    "L05": lambda p: p["outcome"] in ("rescued",),
    "L06": lambda p: p["group"] == "ta",
    "L07": lambda p: p["group"] == "te",
    "L08": lambda p: p["outcome"] in ("missing", "unidentified_body") and p["home"] == "Rasuwa" or (
        p["outcome"] == "missing" and p["group"] == "np_migrant" and rng.random() < 0.3),
    "L09": lambda p: p["group"] in ("ta", "te", "hi") and p["outcome"] != "dead_identified",
    "L10": lambda p: p["group"] in ("np_local", "np_migrant") and p["outcome"] in ("missing", "unidentified_body", "dead_identified", "rescued"),
    "L11": lambda p: p["group"] in ("np_local", "np_migrant") and p["outcome"] in ("missing", "unidentified_body", "dead_identified", "rescued", "injured"),
    "L12": lambda p: p["outcome"] == "injured",
}
FORCE = {"L05": ["P001", "P005"], "L08": ["P001", "P003"], "L11": ["P001", "P003", "P004", "P005"],
         "L04": ["P004"], "L03": ["P002"]}
NEVER = {"P001": {"L03", "L01", "L04", "L10", "L12"}, "P002": {"L05", "L08", "L11"}}

# ---------------- Spelling drift when a list's writer writes a name ----------------
DEV_SWAPS = [("व", "भ", 0.25), ("श", "स", 0.2), ("ी", "ि", 0.15), ("ू", "ु", 0.15), ("ङ", "ङ्ग", 0.1)]


def drift_dev(s, foreign):
    for a, b, pr in DEV_SWAPS:
        if a in s and rng.random() < (pr * (1.6 if foreign else 0.6)):
            s = s.replace(a, b, 1)
    return s


def drift_lat(s):
    if rng.random() < 0.12:
        for d in ("ll", "ss", "nn", "ee", "aa", "dd"):
            if d in s:
                s = s.replace(d, d[0], 1)
                break
    if rng.random() < 0.08 and len(s) > 4:
        vowels = "aeiu"
        j = rng.randrange(1, len(s) - 1)
        if s[j] in vowels:
            s = s[:j] + rng.choice(vowels) + s[j + 1:]
    return s


def write_name(p, script, list_id):
    foreign = p["group"] in ("ta", "te", "hi")
    words = []
    for role, part in p["parts"]:
        v = part[script]
        if isinstance(v, list):
            # canonical 65%, otherwise a variant
            w = v[0] if (len(v) == 1 or rng.random() < 0.65) else rng.choice(v[1:])
        else:
            w = v
        if script == "dev":
            w = drift_dev(w, foreign)
        elif script == "lat":
            w = drift_lat(w)
        words.append(w)
    # English-language lists often flip Telugu family-first order
    if p["order"] == "family_given" and script in ("lat", "dev") and rng.random() < 0.4:
        words = words[1:] + words[:1]
    name = " ".join(words)
    if script == "lat" and rng.random() < 0.5:
        name = name.upper()
    return name


def write_place(p, script):
    pl = PLACES[p["home"]]
    idx = {"lat": 0, "dev": 1, "ta": 2, "te": 3}[script]
    v = pl[idx]
    w = v[0] if isinstance(v, str) is False and (len(v) == 1 or rng.random() < 0.6) else (v if isinstance(v, str) else rng.choice(v))
    if pl[4] == "Nepal":
        if script == "dev":
            nums = str.maketrans("0123456789", "०१२३४५६७८९")
            return f"{w}-{str(p['ward']).translate(nums)}" if p["ward"] else w
        return f"{w}-{p['ward']}" if p["ward"] else w
    st = STATE_LABEL[pl[4]][idx]
    st = st[0] if isinstance(st, list) else st
    if script == "lat":
        return rng.choice([w, f"{w}, {st}", f"{w} ({st})", f"{w}, India"])
    if script == "dev":
        return rng.choice([w, f"{w}, {st}", f"{st}, भारत"])  # clerk may only write the state
    return w


def write_age(p, list_type):
    a = p["age"]
    r = rng.random()
    if list_type == "unidentified_body":
        lo = max(1, (a // 10) * 10 - 5 + rng.choice([-5, 0, 5]))
        return f"{lo}-{lo + 10}"
    if r < 0.08:
        return ""  # left blank
    if r < 0.25:
        return str(a + rng.choice([-3, -2, -1, 1, 2, 3]))  # estimate
    if r < 0.33:
        return f"~{round(a / 5) * 5}"
    return str(a)


SEX_WORD = {"dev": {"M": ["पु", "पुरुष", "पु."], "F": ["म", "महिला", "म."]},
            "lat": {"M": ["M", "Male"], "F": ["F", "Female"]},
            "ta": {"M": ["ஆண்"], "F": ["பெண்"]},
            "te": {"M": ["పు"], "F": ["స్త్రీ"]}}

CLOTHES = ["red jacket", "blue tracksuit", "black trousers", "green kurta", "grey sweater",
           "yellow raincoat", "white shirt", "brown shawl", "pink sari", "orange cap"]
CLOTHES_DEV = {"red jacket": "रातो ज्याकेट", "blue tracksuit": "निलो ट्र्याकसुट", "black trousers": "कालो पाइन्ट",
               "green kurta": "हरियो कुर्ता", "grey sweater": "खरानी रङको स्वेटर", "yellow raincoat": "पहेंलो रेनकोट",
               "white shirt": "सेतो सर्ट", "brown shawl": "खैरो सल", "pink sari": "गुलाबी सारी", "orange cap": "सुन्तला टोपी"}

records = []
rec_n = 0
for (lid, site, dist, date, ltype, script, style, img, n_rows) in LISTS:
    forced = [p for p in people if p["person_id"] in FORCE.get(lid, [])]
    pool = [p for p in people if p not in forced and ELIGIBLE[lid](p)
            and lid not in NEVER.get(p["person_id"], set())]
    rng.shuffle(pool)
    chosen = forced + pool[: max(0, n_rows - len(forced))]
    if lid in ("L01", "L03", "L04", "L05", "L06", "L07", "L08"):
        chosen = chosen[:n_rows]
        rng.shuffle(chosen)
    for row_no, p in enumerate(chosen, 1):
        rec_n += 1
        r = {"record_id": f"R{rec_n:04d}", "list_id": lid, "row": row_no, "person_id": p["person_id"],
             "script": script, "list_type": ltype}
        if ltype == "unidentified_body":
            cl = rng.choice(CLOTHES)
            r["name_as_written"] = ""
            r["note_as_written"] = f"{CLOTHES_DEV[cl]}; {rng.choice(['रुद्राक्ष माला', 'हातमा घडी', 'कानमा मुन्द्रा', 'चप्पल', '—'])}"
            r["note_en"] = cl
            r["address_as_written"] = ""
        else:
            r["name_as_written"] = write_name(p, script, lid)
            r["address_as_written"] = write_place(p, script)
            r["note_as_written"] = ""
            r["note_en"] = ""
        r["age_as_written"] = write_age(p, ltype)
        r["sex_as_written"] = rng.choice(SEX_WORD[script][p["sex"]])
        records.append(r)

# Hero's handwritten entry is fixed so the demo is repeatable
for r in records:
    if r["person_id"] == "P001" and r["list_id"] == "L05":
        r.update(name_as_written="छिरीङ तामाङ्ग", age_as_written="६०", sex_as_written="पु",
                 address_as_written="रसुवा")
    if r["person_id"] == "P001" and r["list_id"] == "L08":
        r.update(name_as_written="छिरिङ तामाङ", age_as_written="५८", sex_as_written="पु",
                 address_as_written="रसुवा-४")
    if r["person_id"] == "P002" and r["list_id"] == "L03":
        r.update(name_as_written="TSERING TAMANG", age_as_written="24", sex_as_written="M",
                 address_as_written="NUWAKOT-2")
    if r["person_id"] == "P005" and r["list_id"] == "L05":
        r.update(name_as_written="सोनम घले", age_as_written="१२", sex_as_written="पु",
                 address_as_written="रसुवा-३")

# Devanagari digits on Nepali lists for ages
nums = str.maketrans("0123456789", "०१२३४५६७८९")
for r in records:
    if r["script"] == "dev" and rng.random() < 0.7:
        r["age_as_written"] = r["age_as_written"].translate(nums)

# ---------------- Queries (family searches) ----------------
listed = {}
for r in records:
    listed.setdefault(r["person_id"], []).append(r)
queries = []
qn = 0


def add_q(p, script, note, expect):
    global qn
    qn += 1
    name = p["name_" + script]
    # family member types a casual spelling sometimes
    if script == "lat":
        name = drift_lat(name).lower() if rng.random() < 0.5 else name
    if p["order"] == "initial_given" and rng.random() < 0.6:
        name = name.split(" ", 1)[1]  # families often type only the given name
    queries.append({"query_id": f"Q{qn:03d}", "searcher_script": script, "query_name": name,
                    "age_min": max(0, p["age"] - 5), "age_max": p["age"] + 5, "sex": p["sex"],
                    "home": p["home"], "expected_person_id": expect, "expected_records":
                    ";".join(r["record_id"] for r in listed.get(p["person_id"], []) if r["name_as_written"]),
                    "note": note})


# Hero query (English letters, her own romanisation), exactly as in the demo
qn += 1
queries.append({"query_id": f"Q{qn:03d}", "searcher_script": "lat", "query_name": "Tsering Tamang",
                "age_min": 53, "age_max": 63, "sex": "M", "home": "Rasuwa",
                "expected_person_id": "P001",
                "expected_records": ";".join(r["record_id"] for r in listed["P001"]),
                "note": "demo hero: daughter types English letters; must NOT rank the 24-year-old TSERING TAMANG first"})
SCRIPT_FOR_GROUP = {"np_local": ["dev", "lat"], "np_migrant": ["dev", "lat"], "ta": ["ta", "lat"],
                    "te": ["te", "lat"], "hi": ["dev", "lat"]}
cands = [p for p in people if p["person_id"] in listed and p["person_id"] != "P001"
         and any(r["name_as_written"] for r in listed[p["person_id"]])]
rng.shuffle(cands)
for p in cands[:90]:
    add_q(p, rng.choice(SCRIPT_FOR_GROUP[p["group"]]), "listed person", p["person_id"])
# People on no list at all: correct answer is "no match yet"
unlisted = [p for p in people if p["person_id"] not in listed]
for p in unlisted[:20]:
    add_q(p, rng.choice(SCRIPT_FOR_GROUP[p["group"]]), "not on any list: expect no confident match", "")

# ---------------- Write files ----------------
def write_csv(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


pcols = ["person_id", "group", "sex", "age", "minor", "home", "ward", "occupation", "outcome",
         "name_lat", "name_dev", "name_ta", "name_te", "order"]
write_csv(OUT / "people.csv", people, pcols)
write_csv(OUT / "lists.csv", [dict(zip(["list_id", "site", "district", "date", "list_type", "script", "style",
                                         "image", "n_rows"], l)) for l in LISTS],
          ["list_id", "site", "district", "date", "list_type", "script", "style", "image", "n_rows"])
write_csv(OUT / "records.csv", records, ["record_id", "list_id", "row", "person_id", "script", "list_type",
                                         "name_as_written", "age_as_written", "sex_as_written",
                                         "address_as_written", "note_as_written", "note_en"])
write_csv(OUT / "queries.csv", queries, ["query_id", "searcher_script", "query_name", "age_min", "age_max", "sex",
                                         "home", "expected_person_id", "expected_records", "note"])
summary = {
    "people": len(people), "records": len(records), "queries": len(queries),
    "people_on_no_list": len(unlisted), "minors": sum(p["minor"] for p in people),
    "groups": {g: sum(p["group"] == g for p in people) for g, _ in GROUP_SHARE},
    "outcomes": {o: sum(p["outcome"] == o for p in people) for o, _ in OUTCOMES},
    "records_per_list": {l[0]: sum(r["list_id"] == l[0] for r in records) for l in LISTS},
    "seed": SEED,
}
(OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(summary, indent=2))
