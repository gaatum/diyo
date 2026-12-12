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
    q, qi, qs = tokens(query)
    c, ci, cs = tokens(candidate)
    if not q or not c:
        return 0.0, ["name could not be read"]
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
    return score, notes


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


def place_similarity(query, candidate):
    if not query or not candidate:
        return None
    q = key(query)
    c = key(candidate)
    if not q or not c:
        return None
    # best agreement between any one place word typed and any one on the list
    pair = max((fuzz.ratio(a, b) for a in q.split() for b in c.split() if len(a) > 2 and len(b) > 2), default=0)
    return max(pair, fuzz.token_set_ratio(q, c)) / 100.0


WEIGHTS = {"name": 0.6, "age": 0.15, "sex": 0.1, "place": 0.15}
THRESHOLD = 0.7
MIN_NAME = 0.7


def score(search, record):
    """Score one saved search against one listed record.

    Returns (total 0..1, parts) where parts explain each component in terms of
    what the searcher typed, so the explanation itself leaks nothing new.
    """
    parts = []
    total_w = 0.0
    total = 0.0

    ns, notes = name_similarity(search["name"], record["name"])
    parts.append({"field": "name", "score": round(ns, 2),
                  "text": f"name sounds {'very ' if ns > 0.9 else ''}similar to what you typed ({round(ns * 100)}%)",
                  "notes": notes})
    total += WEIGHTS["name"] * ns
    total_w += WEIGHTS["name"]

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

    ss, rs = norm_sex(search.get("sex")), norm_sex(record.get("sex"))
    if ss and rs:
        s = 1.0 if ss == rs else 0.0
        parts.append({"field": "sex", "score": s, "text": "sex matches" if s else "sex does not match", "notes": []})
        total += WEIGHTS["sex"] * s
        total_w += WEIGHTS["sex"]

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
    return round(final, 3), parts


def band(value):
    if value >= 0.85:
        return "strong"
    if value >= 0.72:
        return "medium"
    return "weak"
