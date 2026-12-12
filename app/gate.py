"""Privacy gate: what a searcher may see, and when.

Before the check: only the confidence and an explanation phrased in terms of
what the searcher typed. After a correct answer to a detail the searcher did
not give: the site, list type, date and a crop of that one row. Children are
never revealed here; the family is sent to a protection desk instead.
"""
import json
import secrets
import time
from datetime import date

from . import db, match

MAX_TRIES = 3
LOCK_SECONDS = 3600  # wrong answers count per listed person, across all searches, for this long
MINOR_AGE = 18

LIST_KIND = {
    "injured": "a list of people being treated",
    "rescued": "a list of people who were rescued",
    "sheltered": "a list of people staying at a shelter or camp",
    "missing": "a list of people reported missing",
    "dead": "a list posted at a morgue or about people not yet identified",
    "unidentified": "a list posted at a morgue or about people not yet identified",
}

NEXT_STEP = {
    "injured": "Ask at the ward or reception desk of {site}",
    "rescued": "Ask at the desk of {site} that keeps the rescue register",
    "sheltered": "Ask the camp or shelter manager at {site}",
    "missing": "Ask whoever posted this list at {site}; they may hold the report",
    "dead": "Ask the staff at {site}. Bring someone with you if you can",
    "unidentified": "Ask the staff at {site}. Bring someone with you if you can",
}

# common short forms people type for places (lower case, Latin)
PLACE_ALIASES = {
    "trichy": "tiruchirappalli tiruchi", "tiruchi": "tiruchirappalli", "tiruchy": "tiruchirappalli tiruchi",
    "tiruchirappalli": "tiruchi trichy", "tiruchirapalli": "tiruchi trichy",
    "ktm": "kathmandu", "kathmandu valley": "kathmandu",
    "madras": "chennai", "bezawada": "vijayawada", "rajahmundry": "rajamahendravaram",
}

QUESTIONS = {
    "place": "What is their home village, town or ward?",
    "age": "About how old are they?",
    "sex": "Are they male or female?",
}


def _given(query, field):
    return bool(str(query.get(field) or "").strip())


def check_field(query, rec):
    """Pick a detail the searcher has not typed yet and the list does hold."""
    for field, rec_key in (("place", "r_place"), ("age", "r_age"), ("sex", "r_sex")):
        if not _given(query, field) and str(rec[rec_key] or "").strip():
            return field
    return None  # searcher already gave everything the list holds


def confirmed_beyond_name(row):
    """True if a detail other than the name was typed and agrees with the list."""
    return any(p["field"] != "name" and p["score"] >= 0.7 for p in json.loads(row["why_json"]))


def needs_desk(row):
    """No question can be asked and nothing but the name agrees: too weak to reveal."""
    field = check_field(json.loads(row["query_json"]), row)
    return field is None and not confirmed_beyond_name(row)


def kind(row):
    if (row["notice"] if "notice" in row.keys() else None) == "declaration":
        return ("a ward notice listing missing people who are about to be declared dead; "
                "families usually have only a few days to object")
    return LIST_KIND.get(row["list_type"], "a posted list")


def is_minor(rec):
    """A child on the list, or a child being searched for. Either way, never revealed here.

    Lists often leave the age blank, so the age the searcher typed counts too."""
    age = match.parse_age(rec["r_age"])
    if age is not None and age < MINOR_AGE:
        return True
    if "query_json" in rec.keys():
        try:
            typed = match.parse_age(str(json.loads(rec["query_json"] or "{}").get("age") or ""))
        except (TypeError, ValueError):
            typed = None
        if typed is not None and typed < MINOR_AGE:
            return True
    return False


def wrong_tries(row):
    """Wrong answers about this listed person in the last hour, from any search.

    Counting per person, not per match, stops a fresh search from resetting the count."""
    since = time.time() - LOCK_SECONDS
    r = db.q1("SELECT COUNT(*) AS n FROM wrong_answers WHERE record_id=? AND at>?", (row["record_id"], since))
    return max(r["n"] if r else 0, row["tries"])


def ref_code(mid):
    return mid[2:8].upper()


def public_view(row):
    """What a searcher sees before any check."""
    query = json.loads(row["query_json"])
    field = check_field(query, row)
    minor = is_minor(row)
    desk = not minor and needs_desk(row)
    view = {
        "match_id": row["id"],
        "confidence": row["confidence"],
        "band": match.band(row["confidence"]),
        "why": json.loads(row["why_json"]),
        "minor": minor,
        "check_question": None if (minor or desk) else (QUESTIONS[field] if field else None),
        "list_kind": kind(row),
        "locked": wrong_tries(row) >= MAX_TRIES,
    }
    if minor:
        view["protection"] = (
            "This may be a child. For their safety, details are shared only through the Red Cross "
            f"or police desk. Give them reference {ref_code(row['id'])}.")
    elif desk:
        view["minor"] = True  # same protected path in the interface
        view["protection"] = (
            "Only the name agrees, and this list holds no other detail we can check with you. "
            f"To protect the person, ask a Red Cross or police desk and give them reference {ref_code(row['id'])}.")
    return view


def _expand_place(text):
    t = (text or "").strip().lower()
    for short, full in PLACE_ALIASES.items():
        if short in t:
            t = t + " " + full
    return t


def answer_ok(field, answer, row):
    if field is None:
        return True
    if field == "place":
        s = match.place_similarity(_expand_place(answer), row["r_place"])
        return s is not None and s >= 0.75
    if field == "age":
        a, b = match.parse_age(answer), match.parse_age(row["r_age"])
        return a is not None and b is not None and abs(a - b) <= 5
    if field == "sex":
        return match.norm_sex(answer) is not None and match.norm_sex(answer) == match.norm_sex(row["r_sex"])
    return False


def check(mid, answer):
    """Returns (status_code, body)."""
    row = db.get_match(mid)
    if row is None:
        return 404, {"error": "unknown match"}
    if is_minor(row) or needs_desk(row):
        return 200, {"ok": False, "minor": True, "protection": public_view(row)["protection"]}
    tries = wrong_tries(row)
    if tries >= MAX_TRIES:
        return 200, {"ok": False, "tries_left": 0, "locked": True}
    field = check_field(json.loads(row["query_json"]), row)
    if not answer_ok(field, answer, row):
        db.execute("UPDATE matches SET tries = tries + 1 WHERE id=?", (mid,))
        db.execute("INSERT INTO wrong_answers(record_id, at) VALUES (?,?)", (row["record_id"], time.time()))
        left = MAX_TRIES - tries - 1
        return 200, {"ok": False, "tries_left": left, "locked": left <= 0}
    key = row["reveal_key"] or secrets.token_urlsafe(12)
    db.execute("UPDATE matches SET reveal_key=?, seen=1 WHERE id=?", (key, mid))
    return 200, {"ok": True, "reveal": reveal(row, key)}


def _nice_date(iso):
    try:
        d = date.fromisoformat(iso)
        return f"{d.day} " + d.strftime("%b %Y")  # "%-d" is not supported on Windows
    except (TypeError, ValueError):
        return iso or "an unknown date"


def reveal(row, key):
    has_box = bool(json.loads(row["box_json"] or "null"))
    when = _nice_date(row["photo_date"])
    step = NEXT_STEP.get(row["list_type"], "Ask at {site}").format(site=row["site"])
    return {
        "site": row["site"],
        "list_type": row["list_type"],
        "list_kind": kind(row),
        "photo_date": row["photo_date"],
        "listed_name": row["r_name"],
        "crop_url": f"/api/match/{row['id']}/crop?k={key}" if has_box else None,
        "next_step": f"{step}, and show them this list photo from {when}. "
                     "This is a possible match, not a confirmation. Lists can be wrong or out of date.",
    }
