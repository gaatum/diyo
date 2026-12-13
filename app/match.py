"""Cross-script name matching.

Every name, in any of the supported scripts, is turned into a rough Latin
"sound key". Keys are compared with fuzzy string similarity, so
"Shrestha", "श्रेष्ठ" and "Sresta" land close together.

Supported scripts: Devanagari (Nepali, Hindi), Tamil, Telugu, Latin.
Other scripts (Chinese, Tibetan) fall through untransliterated and will
only match text in the same script; the UI flags this.
"""
import re
import unicodedata

from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate
from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein

SCRIPT_RANGES = {
    "deva": (0x0900, 0x097F),
    "tamil": (0x0B80, 0x0BFF),
    "telugu": (0x0C00, 0x0C7F),
}
SANSCRIPT = {
    "deva": sanscript.DEVANAGARI,
    "tamil": sanscript.TAMIL,
    "telugu": sanscript.TELUGU,
}
DIGITS = str.maketrans("०१२३४५६७८९௦௧௨௩௪௫௬௭௮௯౦౧౨౩౪౫౬౭౮౯", "012345678901234567890123456789")


def detect_script(text):
    counts = {k: 0 for k in SCRIPT_RANGES}
    latin = other = 0
    for ch in text:
        o = ord(ch)
        for k, (a, b) in SCRIPT_RANGES.items():
            if a <= o <= b:
                counts[k] += 1
                break
        else:
            if ch.isascii() and ch.isalpha():
                latin += 1
            elif ch.isalpha():
                other += 1
    best = max(counts, key=counts.get)
    if counts[best] == 0:
        return "other" if other > latin else "latin"
    return best


# Ordered rewrite rules applied to the diacritic-free Latin form.
# They merge spellings that differ only by how a name was romanised.
RULES = [
    (r"[^a-z ]", ""),
    (r"aa+", "a"), (r"ee+", "i"), (r"ii+", "i"), (r"oo+", "u"), (r"uu+", "u"),
    (r"sh|ss", "s"), (r"ch|c", "s"), (r"ts", "s"), (r"z", "j"),
    (r"([kgtdpbj])h", r"\1"),
    (r"w|v", "b"),
    (r"ng\b", "n"), (r"n(?=[kg])", "n"),
    (r"([kgtdpb])", lambda m: {"g": "k", "d": "t", "b": "p"}.get(m.group(1), m.group(1))),
    (r"q", "k"), (r"x", "ks"), (r"f", "p"),
    (r"y(?=[aeiou])", "y"),
    (r"e", "i"), (r"o", "u"),
    (r"(.)\1+", r"\1"),
    (r"(?<=[^aeiu ])a\b", ""),  # drop final schwa: rama -> ram, lama -> lam
    (r"(?<=[^aeiuy ])u\b", "u"),
    (r"mh\b", "n"),  # Devanagari anusvara: simh (सिंह) -> sin, as Singh
]


def to_latin(text):
    text = unicodedata.normalize("NFC", text or "").translate(DIGITS)
    script = detect_script(text)
    if script in SANSCRIPT:
        text = transliterate(text, SANSCRIPT[script], sanscript.IAST)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.lower(), script


def tokens(text):
    """Split a name into sound-key tokens; drop initials like 'K.' or 'சு.'."""
    latin, script = to_latin(text)
    out, initials = [], []
    for raw in re.split(r"[\s,]+", latin):
        if not raw:
            continue
        is_initial = raw.endswith(".") or len(re.sub(r"[^a-z]", "", raw)) <= 1
        key = raw
        for pat, rep in RULES:
            key = re.sub(pat, rep, key)
        key = key.strip()
        if not key:
            continue
        (initials if is_initial else out).append(key)
    return out, initials, script


def key(text):
    t, _, _ = tokens(text)
    return " ".join(t)


def name_similarity(query, candidate):
    """0..1 similarity between a searched name and a listed name, plus notes."""
    score, notes, _ = _name_match(query, candidate)
    return score, notes


def _name_match(query, candidate):
    """Like name_similarity, plus the agreement of the weakest name part typed.

    The weakest part matters because a shared family name (Tamang, Lama,
    Pariyar) can make two different people look alike on average."""
    q, qi, qs = tokens(query)
    c, ci, cs = tokens(candidate)
    if not q or not c:
        return 0.0, ["name could not be read"], 0.0
    notes = []
    # each query token finds its best partner among candidate tokens
    per = []
    for qt in q:
        best = max(fuzz.ratio(qt, ct) for ct in c) / 100.0
        per.append(best)
    token_score = sum(per) / len(per)
    whole = fuzz.token_sort_ratio(" ".join(q), " ".join(c)) / 100.0
    score = max(whole, token_score * (0.92 if len(q) < len(c) else 1.0))
    if len(q) < len(c):
        notes.append("you gave fewer name parts than the list shows")
    if qs != cs:
        notes.append(f"compared across scripts ({label(qs)} to {label(cs)})")
    if "other" in (qs, cs):
        notes.append("this script is not transliterated yet, so cross-script matching is weak")
        score *= 0.8
    if ci:
        notes.append("the list gives an initial (often the father's name), ignored for matching")
    weakest = min((_part_agreement(qt, c) for qt in q if len(qt) > 2), default=score) if len(q) > 1 else score
    return score, notes, weakest


def _consonants(text):
    return re.sub(r"[aeiouy]", "", text)


def _part_agreement(part, candidate_parts):
    """How well one typed name part is found on the list.

    Allows one changed letter (Rao / Rav), changed vowels (Poudel / Paudyal)
    and compound names written as one word on the list (Dil Kumar / Dilkumar)."""
    best = max(fuzz.ratio(part, ct) for ct in candidate_parts) / 100.0
    for ct in candidate_parts:
        if Levenshtein.distance(part, ct) <= 1 or part in ct:
            return 1.0
        # vowels drift most between spellings (Poudel / Paudyal)
        a, b = _consonants(part), _consonants(ct)
        if len(a) >= 3 and Levenshtein.distance(a, b) <= 1 and fuzz.ratio(part, ct) >= 60:
            best = max(best, MIN_NAME_PART)
    return best


def label(script):
    return {"deva": "Devanagari", "tamil": "Tamil", "telugu": "Telugu", "latin": "Latin", "other": "another script"}[script]


def parse_age(value):
    if value is None:
        return None
    m = re.search(r"\d+", str(value).translate(DIGITS))
    return int(m.group()) if m else None


SEX_WORDS = {
    "m": "M", "male": "M", "पु": "M", "पुरुष": "M", "ஆ": "M", "ஆண்": "M", "పు": "M", "పురుషుడు": "M",
    "f": "F", "female": "F", "म": "F", "महिला": "F", "स्त्री": "F", "பெ": "F", "பெண்": "F", "స్త్రీ": "F", "మ": "F",
}


def norm_sex(value):
    if not value:
        return None
    return SEX_WORDS.get(str(value).strip().lower().rstrip("."))


# common short or old forms of place names (lower case, Latin)
PLACE_ALIASES = {
    "trichy": "tiruchirappalli tiruchi", "tiruchi": "tiruchirappalli", "tiruchy": "tiruchirappalli tiruchi",
    "trichi": "tiruchirappalli tiruchi",
    "tiruchirappalli": "tiruchi trichy", "tiruchirapalli": "tiruchi trichy",
    "ktm": "kathmandu", "kathmandu valley": "kathmandu",
    "madras": "chennai", "chennai": "madras", "bezawada": "vijayawada", "rajahmundry": "rajamahendravaram",
    "banaras": "varanasi", "benares": "varanasi", "varanasi": "banaras",
}


def expand_place(text):
    t = (text or "").strip().lower()
    for short, full in PLACE_ALIASES.items():
        if short in t:
            t = t + " " + full
    return t


def place_similarity(query, candidate):
    if not query or not candidate:
        return None
    q = key(expand_place(query))
    c = key(expand_place(candidate))
    if not q or not c:
        return None
    # best agreement between any one place word typed and any one on the list
    pair = max((fuzz.ratio(a, b) for a in q.split() for b in c.split() if len(a) > 2 and len(b) > 2), default=0)
    return max(pair, fuzz.token_set_ratio(q, c)) / 100.0


WEIGHTS = {"name": 0.6, "age": 0.15, "sex": 0.1, "place": 0.15}
THRESHOLD = 0.7
MIN_NAME = 0.7
# Below this, one typed name part (often the given name) has no partner on the list.
MIN_NAME_PART = 0.7
# Below this the home area only loosely agrees. Place text varies too much
# (a ward on one list, only the state on another) to count as a clear conflict.
PLACE_LOOSE = 0.6
# Score given to a match that has a conflict or no support: shown nowhere, never alerted.
HELD_BACK = 0.65


def score(search, record):
    """Score one saved search against one listed record.

    Returns (total 0..1, parts) where parts explain each component in terms of
    what the searcher typed, so the explanation itself leaks nothing new.

    A match reaches alert level only if, besides a similar name, at least one
    other detail the searcher gave agrees with the list and none clearly
    disagrees. Namesakes are common (Tsering Tamang, Pasang Tamang), so a name alone
    is not enough to tell a family "this may be them".
    """
    parts = []
    total_w = 0.0
    total = 0.0

    ns, notes, weakest = _name_match(search["name"], record["name"])
    name_part = {"field": "name", "score": round(ns, 2),
                 "text": f"name sounds {'very ' if ns > 0.9 else ''}similar to what you typed ({round(ns * 100)}%)",
                 "notes": notes}
    parts.append(name_part)
    total += WEIGHTS["name"] * ns
    total_w += WEIGHTS["name"]
    conflicts = []
    if weakest < MIN_NAME_PART:
        conflicts.append("only part of the name agrees, for example the family name")

    sa, ra = parse_age(search.get("age")), parse_age(record.get("age"))
    if sa is not None and ra is not None:
        d = abs(sa - ra)
        # lenient: ages on posted lists are guesses, and digits are the
        # field our photo test misread most often
        s = 1.0 if d <= 3 else 0.7 if d <= 7 else 0.3 if d <= 15 else 0.0
        parts.append({"field": "age", "score": s,
                      "text": "age is close to what you gave" if s >= 0.7 else
                      "age is somewhat off from what you gave" if s > 0 else "age is far from what you gave",
                      "notes": ["ages on lists are often estimates, and digits are the hardest part to read from photos"] if d > 3 else []})
        total += WEIGHTS["age"] * s
        total_w += WEIGHTS["age"]
        if s == 0.0:
            conflicts.append("the age is more than 15 years from what you gave")

    ss, rs = norm_sex(search.get("sex")), norm_sex(record.get("sex"))
    if ss and rs:
        s = 1.0 if ss == rs else 0.0
        parts.append({"field": "sex", "score": s, "text": "sex matches" if s else "sex does not match", "notes": []})
        total += WEIGHTS["sex"] * s
        total_w += WEIGHTS["sex"]
        if not s:
            conflicts.append("the sex is different from what you gave")

    ps = place_similarity(search.get("place"), record.get("place"))
    if ps is not None:
        parts.append({"field": "place", "score": round(ps, 2),
                      "text": "home area is similar to what you gave" if ps >= 0.75 else "home area differs from what you gave",
                      "notes": []})
        total += WEIGHTS["place"] * ps
        total_w += WEIGHTS["place"]

    final = total / total_w if total_w else 0.0
    # a poor name match cannot be rescued by the other fields
    if ns < MIN_NAME:
        final = min(final, ns)
    # two loose disagreements together count as one clear one
    loose = [p for p in parts if (p["field"] == "age" and 0 < p["score"] < 0.7)
             or (p["field"] == "place" and p["score"] < PLACE_LOOSE)]
    if len(loose) >= 2:
        conflicts.append("both the age and the home area are some way off from what you gave")
    # Sex agrees half the time by chance, so it counts as support only when
    # neither age nor home area could be compared.
    compared = [p for p in parts if p["field"] in ("age", "place")] or [p for p in parts if p["field"] == "sex"]
    support = [p for p in compared if p["score"] >= 0.7]
    if conflicts or not support:
        final = min(final, HELD_BACK)
        name_part["notes"] = notes + (conflicts or ["nothing you gave besides the name agrees with the list"])
    return round(final, 3), parts


def band(value):
    if value >= 0.85:
        return "strong"
    if value >= 0.72:
        return "medium"
    return "weak"
