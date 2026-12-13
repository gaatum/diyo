"""Optional second reader: Google Cloud Vision text detection.

It reads the same photo a second time so that rows where the two readings
disagree can be flagged for the volunteer. It is off unless all of these hold:

* GOOGLE_VISION_API_KEY is set on the server;
* SECOND_READER_CODE is set, is not the volunteer code, and the request sends it
  in the X-Second-Reader-Code header (the public demo's volunteer code is
  printed on the site, so it cannot protect a paid service);
* the photo is not one of the stored demo lists;
* today's and this month's call counts are under their caps.

Each call is counted before it is made, whether it succeeds or not. The counts
are kept in a small file in DATA_DIR, so they reset if the server's disk is
wiped (for example on a free host that restarts). Set a quota on the Google
Cloud side as well; that is the only limit that cannot reset.
"""
import base64
import hmac
import io
import json
import os
import re
import threading
import time
import unicodedata

import httpx

from . import db

ENDPOINT = "https://vision.googleapis.com/v1/images:annotate"
MAX_EDGE = 2576
AGREE_SCORE = 80  # 0-100; below this the name is marked unclear
_lock = threading.Lock()


class SecondReaderError(Exception):
    """Message is written to be shown to a volunteer."""


def _int_env(name, default):
    try:
        return max(0, int(os.environ.get(name, default)))
    except ValueError:
        return default


def caps():
    return _int_env("GOOGLE_VISION_DAILY_CAP", 50), _int_env("GOOGLE_VISION_MONTHLY_CAP", 500)


def configured():
    code = os.environ.get("SECOND_READER_CODE") or ""
    volunteer = os.environ.get("VOLUNTEER_CODE", "demo")
    return bool(os.environ.get("GOOGLE_VISION_API_KEY")) and len(code) >= 12 and code != volunteer


def authorised(code):
    """True when the second reader may be used for this request."""
    if not configured() or not code:
        return False
    return hmac.compare_digest(str(code).encode(), os.environ["SECOND_READER_CODE"].encode())


# ---------------------------------------------------------------- budget

def _usage_path():
    return os.path.join(db.DATA_DIR, "second_reader_usage.json")


def _load_usage():
    try:
        with open(_usage_path(), encoding="utf-8") as f:
            u = json.load(f)
        return u if isinstance(u, dict) else {}
    except (OSError, ValueError):
        return {}


def usage():
    day, month = time.strftime("%Y-%m-%d", time.gmtime()), time.strftime("%Y-%m", time.gmtime())
    u = _load_usage()
    d_cap, m_cap = caps()
    return {"today": u.get("day", {}).get(day, 0), "daily_cap": d_cap,
            "this_month": u.get("month", {}).get(month, 0), "monthly_cap": m_cap}


def _take_slot():
    """Count one call if the caps allow it. Returns False when a cap is reached."""
    day, month = time.strftime("%Y-%m-%d", time.gmtime()), time.strftime("%Y-%m", time.gmtime())
    d_cap, m_cap = caps()
    with _lock:
        u = _load_usage()
        d = u.get("day", {}).get(day, 0)
        m = u.get("month", {}).get(month, 0)
        if d >= d_cap or m >= m_cap:
            return False
        u = {"day": {day: d + 1}, "month": {month: m + 1}}
        os.makedirs(os.path.dirname(_usage_path()), exist_ok=True)
        tmp = _usage_path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(u, f)
        os.replace(tmp, _usage_path())
        return True


# ---------------------------------------------------------------- reading

def _jpeg(im):
    scale = min(1.0, MAX_EDGE / max(im.width, im.height, 1))
    small = im.convert("RGB")
    if scale < 1.0:
        small = small.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))))
    buf = io.BytesIO()
    small.save(buf, "JPEG", quality=90)
    return buf.getvalue(), scale


def _post(body):
    """One request to the Vision API. Split out so tests can replace it."""
    r = httpx.post(ENDPOINT, json=body, timeout=60,
                   headers={"X-Goog-Api-Key": os.environ["GOOGLE_VISION_API_KEY"]})
    try:
        return r.status_code, r.json()
    except ValueError:
        return r.status_code, {}


def read(im, language_hints=("ne",)):
    """Read a PIL image. Returns {"text": str, "words": [(text, cx, cy)]}.

    Word centres are in the pixel coordinates of the image passed in.
    """
    if not _take_slot():
        raise SecondReaderError("The second reader's daily or monthly limit is reached; it was not used.")
    data, scale = _jpeg(im)
    body = {"requests": [{
        "image": {"content": base64.b64encode(data).decode()},
        "features": [{"type": "DOCUMENT_TEXT_DETECTION"}],
        "imageContext": {"languageHints": list(language_hints)}}]}
    try:
        status, j = _post(body)
    except httpx.HTTPError as e:
        raise SecondReaderError("Could not reach the second reader; it was not used.") from e
    if status != 200:
        # Never include the response body: it can echo request details.
        raise SecondReaderError(f"The second reader failed (HTTP {status}); it was not used.")
    res = (j.get("responses") or [{}])[0]
    if res.get("error"):
        raise SecondReaderError("The second reader could not read this photo; it was not used.")
    ann = res.get("fullTextAnnotation") or {}
    words = []
    for page in ann.get("pages", []):
        for block in page.get("blocks", []):
            for para in block.get("paragraphs", []):
                for w in para.get("words", []):
                    t = "".join(s.get("text", "") for s in w.get("symbols", []))
                    vs = (w.get("boundingBox") or {}).get("vertices") or []
                    if not t or not vs:
                        continue
                    cx = sum(v.get("x", 0) for v in vs) / len(vs) / scale
                    cy = sum(v.get("y", 0) for v in vs) / len(vs) / scale
                    words.append((t, cx, cy))
    return {"text": ann.get("text", ""), "words": words}


# ---------------------------------------------------------------- comparing

def _norm(s):
    s = unicodedata.normalize("NFC", s or "")
    return re.sub(r"[\s​-‍।॥|.,;:!?'\"()\[\]\-–—/]", "", s)


def _row_text(row, reading):
    box = row.get("box")
    if not box:
        return None
    x0, y0, x1, y1 = box
    inside = [w for w in reading["words"] if x0 <= w[1] <= x1 and y0 <= w[2] <= y1]
    inside.sort(key=lambda w: w[1])
    return " ".join(w[0] for w in inside)


def compare(rows, reading):
    """Add second_reading / second_agrees to each row; mark disagreeing names unclear.

    Returns the number of rows whose name the second reader did not find.
    """
    from rapidfuzz import fuzz
    full = _norm(reading["text"])
    disagree = 0
    for row in rows:
        name = _norm(row.get("name"))
        if not name:
            continue
        seen = _row_text(row, reading)
        target = _norm(seen) if seen is not None else full
        if not target:
            score = 0
        elif len(target) >= len(name):
            score = fuzz.partial_ratio(name, target)  # the row also holds age, place...
        else:
            score = fuzz.ratio(name, target)  # a short reading must not pass as a part match
        row["second_reading"] = (seen if seen is not None else "")[:200]
        row["second_agrees"] = score >= AGREE_SCORE
        if not row["second_agrees"]:
            disagree += 1
            if "name" not in row["unclear"]:
                row["unclear"].append("name")
    return disagree
