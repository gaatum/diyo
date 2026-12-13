"""Extraction: photo of a posted list -> rows (contract 3.1).

Order of engines: cache (known seed image) -> vision model (needs
ANTHROPIC_API_KEY) -> Tesseract (offline fallback, poor accuracy).
A new (not cached) photo can also be read by an optional second reader
(app/second_reader.py); rows where the two disagree are marked unclear.
"""
import base64
import csv
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_FILE = ROOT / "seed" / "postings.json"
MAX_EDGE = 2576
MAX_TOKENS_VISUAL = 4784
DEFAULT_MODEL = "claude-opus-5-5"

LANGS = {"deva": "nep+eng", "tam": "tam+eng", "tel": "tel+eng", "latn": "eng",
         "devanagari": "nep+eng", "tamil": "tam+eng", "telugu": "tel+eng", "latin": "eng"}
TESSERACT_TIMEOUT = 25
TESSERACT_MAX_EDGE = 1600
DEMO_NO_READER = ("This public demo has no photo-reading service, so it can only read the sample "
                  "lists. Tap a \"Use sample list\" button above, or try L04 or L05 from the repo's seed/img folder.")
FIELDS = ["row_no", "name", "age", "sex", "place", "note"]

PROMPT = (
    "This is a photo of a paper list posted on a wall after a disaster. "
    "Read every row. Copy all text exactly as written, in its original script "
    "(Devanagari, Tamil, Telugu or Latin). Never translate, transliterate or "
    "correct names or spellings. Keep digits as written. If a field is "
    "unreadable or you are unsure, put your best reading and add the field "
    "name to that row's \"unclear\" list; do not guess silently. Leave a "
    "field as an empty string if the list has no such column. For each row "
    "give a tight bounding box [x0, y0, x1, y1] in pixels of the image you "
    "see, covering that whole row. Also give the list title and date if "
    "printed (null if absent)."
)

# Extra guidance for handwritten Nepali lists. On a test with real handwritten
# Nepali lines, the model sometimes replaced an unclear word with a common name
# or dictionary word, and misread handwritten digits in years.
NEPALI_GUIDE = (
    " Most lists are handwritten in Nepali (Devanagari). Copy each name letter "
    "by letter as the writer spelled it, even if it looks unusual or misspelled. "
    "Never replace a hard-to-read name or word with a more common name or a "
    "dictionary word, and never fill a gap with a name you know: write only the "
    "letters you can see and mark the field unclear. Handwritten Devanagari "
    "digits are easy to confuse (०-९, especially ६/८, ३/९, ७/९, "
    "१/९ and ४/५): mark the age unclear unless every digit is plain. "
    "Dates are often in Bikram Sambat (years such as २०८३); copy them as "
    "written and do not convert them. When in doubt, mark the field unclear: a "
    "volunteer checks every unclear field, but a confident wrong reading can "
    "hide a missing person."
)

SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "list_date": {"type": ["string", "null"]},
        "rows": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "row_no": {"type": "string"},
                    "name": {"type": "string"},
                    "age": {"type": "string"},
                    "sex": {"type": "string"},
                    "place": {"type": "string"},
                    "note": {"type": "string"},
                    "box": {"type": ["array", "null"], "items": {"type": "number"}},
                    "unclear": {"type": "array", "items": {"type": "string"}},
                },
                "required": FIELDS + ["box", "unclear"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["title", "list_date", "rows"],
    "additionalProperties": False,
}


class ExtractError(Exception):
    """Message is written to be shown to a volunteer."""


def image_hash(image_bytes: bytes) -> str:
    return hashlib.sha256(image_bytes).hexdigest()


def _open(image_bytes):
    try:
        from PIL import Image, ImageOps
        im = Image.open(io.BytesIO(image_bytes))
        im.load()
        return ImageOps.exif_transpose(im)
    except Exception as e:  # noqa: BLE001
        raise ExtractError("That file could not be read as a photo. Try taking the picture again.") from e


def _empty(engine, model, im, warnings):
    return {"engine": engine, "model": model, "image_w": im.width, "image_h": im.height,
            "title": "", "list_date": None, "rows": [], "warnings": list(warnings)}


def _clean_row(r, i, sx, sy, w, h):
    row = {k: ("" if r.get(k) is None else str(r.get(k))) for k in FIELDS}
    if not row["row_no"]:
        row["row_no"] = str(i + 1)
    box = r.get("box")
    if isinstance(box, (list, tuple)) and len(box) == 4:
        try:
            x0, y0, x1, y1 = (float(v) for v in box)
            x0, x1 = sorted((x0 * sx, x1 * sx))
            y0, y1 = sorted((y0 * sy, y1 * sy))
            x0, x1 = max(0, x0), min(w, x1)
            y0, y1 = max(0, y0), min(h, y1)
            box = [round(x0), round(y0), round(x1), round(y1)] if x1 > x0 and y1 > y0 else None
        except (TypeError, ValueError):
            box = None
    else:
        box = None
    row["box"] = box
    unclear = r.get("unclear") or []
    row["unclear"] = [u for u in unclear if u in FIELDS]
    return row


# ---------------------------------------------------------------- checks

MAX_AGE = 110


def _digits(text):
    """(value, scripts) for the digits in text, or (None, set()) if none.

    scripts holds one entry per digit script used, so mixed scripts show up.
    """
    value, scripts, seen = 0, set(), False
    for ch in text:
        if ch.isdigit():
            try:
                d = unicodedata.digit(ch)
            except (TypeError, ValueError):
                continue
            seen = True
            value = value * 10 + d
            scripts.add(unicodedata.name(ch, "").rsplit("DIGIT", 1)[0])
    return (value if seen else None), scripts


def _check_row(row):
    """Mark fields that cannot be right as unclear. Returns the fields marked."""
    marked = []

    def mark(field):
        if field not in row["unclear"]:
            row["unclear"].append(field)
            marked.append(field)

    age = row["age"].strip()
    if age:
        value, scripts = _digits(age)
        if value is None or value > MAX_AGE or len(scripts) > 1:
            mark("age")
    if any(c.isdigit() for c in row["name"]):
        mark("name")
    return marked


def _check_date(list_date):
    """Warn when a 4-digit year in the list date is outside any plausible range."""
    if not list_date:
        return None
    for run in re.findall(r"\d{4,}", list_date):
        value, _ = _digits(run)
        if len(run) != 4 or not 1900 <= value <= 2099:
            return (f"The list date \"{list_date}\" has a year that looks wrong; "
                    "check it against the photo.")
    return None


def _check_all(rows, list_date, warnings):
    fixed = sum(1 for r in rows if _check_row(r))
    if fixed:
        warnings.append(f"{fixed} row(s) had an age or name that cannot be right as read; "
                        "those fields are marked unclear.")
    w = _check_date(list_date)
    if w:
        warnings.append(w)
    unclear = sum(1 for r in rows if r["unclear"])
    if unclear:
        warnings.append(f"{unclear} of {len(rows)} rows have fields the reader was unsure of "
                        "(highlighted). Check those against the photo first.")


# ---------------------------------------------------------------- cache

def _cache_lookup(image_bytes):
    if not SEED_FILE.exists():
        return None
    try:
        postings = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    h = image_hash(image_bytes)
    for p in postings:
        if p.get("sha256") == h and p.get("extraction"):
            out = json.loads(json.dumps(p["extraction"]))
            out["engine"] = "cache"
            out["sample"] = p.get("list_id") or h[:12]
            out.setdefault("warnings", [])
            return out
    return None


# ---------------------------------------------------------------- vision

def _resize_for_vision(im):
    w, h = im.size
    scale = min(1.0, MAX_EDGE / max(w, h))
    while True:
        nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
        if math.ceil(nw / 28) * math.ceil(nh / 28) <= MAX_TOKENS_VISUAL:
            break
        scale *= 0.95
    im = im.convert("RGB")
    if (nw, nh) != (w, h):
        im = im.resize((nw, nh))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return buf.getvalue(), nw, nh


def _call_model(client, model, b64, hint_script):
    prompt = PROMPT + NEPALI_GUIDE
    if hint_script:
        prompt += f" The main script of the list is probably: {hint_script}."
    messages = [{"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64}},
        {"type": "text", "text": prompt}]}]
    output_config = {"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}}
    try:
        return client.beta.messages.create(
            model=model, max_tokens=16000, messages=messages,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            output_config=output_config)
    except TypeError:
        # older SDK without these arguments: pass them through the raw body
        return client.messages.create(
            model=model, max_tokens=16000, messages=messages,
            extra_body={"output_config": output_config})


def _vision(image_bytes, im, hint_script):
    import anthropic
    model = os.environ.get("SCAN_MODEL") or DEFAULT_MODEL
    data, nw, nh = _resize_for_vision(im)
    client = anthropic.Anthropic(max_retries=2, timeout=180)
    try:
        resp = _call_model(client, model, base64.b64encode(data).decode(), hint_script)
    except anthropic.AuthenticationError as e:
        raise ExtractError("The reading service rejected the API key. Check ANTHROPIC_API_KEY.") from e
    except anthropic.RateLimitError as e:
        raise ExtractError("The reading service is busy. Wait a minute and try again.") from e
    except anthropic.APIConnectionError as e:
        raise ExtractError("Could not reach the reading service. Check the connection and try again.") from e
    except anthropic.APIError as e:
        raise ExtractError(f"The reading service failed: {getattr(e, 'message', e)}") from e
    if getattr(resp, "stop_reason", None) == "refusal":
        raise ExtractError("The reading service declined to read this photo. Enter the rows by hand.")
    text = "".join(getattr(b, "text", "") for b in resp.content if getattr(b, "type", "") == "text")
    try:
        parsed = json.loads(text)
    except ValueError as e:
        raise ExtractError("The reading service returned an unreadable answer. Try again.") from e
    warnings = []
    if getattr(resp, "stop_reason", None) == "max_tokens":
        warnings.append("The list was long and the reading was cut off; check that no rows are missing.")
    sx, sy = im.width / nw, im.height / nh
    rows = [_clean_row(r, i, sx, sy, im.width, im.height)
            for i, r in enumerate(parsed.get("rows") or []) if isinstance(r, dict)]
    _check_all(rows, parsed.get("list_date"), warnings)
    out = _empty("vision", getattr(resp, "model", None) or model, im, warnings)
    out.update(title=parsed.get("title") or "", list_date=parsed.get("list_date"), rows=rows)
    return out


# ---------------------------------------------------------------- tesseract

def tesseract_available():
    return shutil.which("tesseract") is not None


def _tesseract(image_bytes, im, hint_script, extra_warning=None):
    warnings = [extra_warning] if extra_warning else []
    warnings.append("Tesseract was used instead of the vision model: expect many errors. Check every row.")
    if not tesseract_available():
        raise ExtractError(
            "No reading service is set up: there is no ANTHROPIC_API_KEY and Tesseract is not installed. "
            "Enter the rows by hand, or ask the site admin to set a key.")
    lang = LANGS.get((hint_script or "").lower(), "nep+eng")
    # Shrink large photos and keep Tesseract to one CPU core with a short timeout,
    # so one upload cannot tie up a small server.
    scale = min(1.0, TESSERACT_MAX_EDGE / max(im.width, im.height, 1))
    small = im.convert("RGB")
    if scale < 1.0:
        small = small.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))))
    env = dict(os.environ, OMP_THREAD_LIMIT="1")

    def run(lng):
        return subprocess.run(["tesseract", path, "-", "-l", lng, "--psm", "4", "tsv"],
                              capture_output=True, text=True, timeout=TESSERACT_TIMEOUT, env=env)

    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "in.png")
        small.save(path)
        try:
            r = run(lang)
            if r.returncode != 0 and lang != "eng":
                warnings.append(f"Language data for {lang} missing; used English only.")
                r = run("eng")
        except subprocess.TimeoutExpired as e:
            raise ExtractError("Reading this photo took too long. Enter the rows by hand.") from e
        if r.returncode != 0:
            raise ExtractError("Tesseract could not read this photo. Enter the rows by hand.")
    lines = {}
    reader = csv.DictReader(io.StringIO(r.stdout), delimiter="\t", quoting=csv.QUOTE_NONE)
    for t in reader:
        txt = (t.get("text") or "").strip()
        if t.get("level") != "5" or not txt:
            continue
        key = (t["block_num"], t["par_num"], t["line_num"])
        x0, y0 = int(int(t["left"]) / scale), int(int(t["top"]) / scale)
        x1, y1 = x0 + int(int(t["width"]) / scale), y0 + int(int(t["height"]) / scale)
        L = lines.setdefault(key, {"words": [], "box": [x0, y0, x1, y1]})
        L["words"].append(txt)
        b = L["box"]
        L["box"] = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]
    rows = []
    for i, L in enumerate(lines.values()):
        row = {k: "" for k in FIELDS}
        row.update(row_no=str(i + 1), name=" ".join(L["words"]), box=L["box"], unclear=["name"])
        rows.append(row)
    out = _empty("tesseract", None, im, warnings)
    out["rows"] = rows
    return out


# ---------------------------------------------------------------- public

def _with_second_reader(out, im, hint_script):
    from . import second_reader
    hints = {"tam": ["ta"], "tamil": ["ta"], "tel": ["te"], "telugu": ["te"],
             "latn": ["en"], "latin": ["en"]}.get((hint_script or "").lower(), ["ne"])
    try:
        reading = second_reader.read(im, hints)
    except second_reader.SecondReaderError as e:
        out["warnings"].append(str(e))
        return out
    n = second_reader.compare(out["rows"], reading)
    out["second_reader"] = "google-vision"
    named = sum(1 for r in out["rows"] if "second_agrees" in r)
    if n:
        out["warnings"].append(f"A second reader disagreed with the name on {n} of {named} rows; "
                               "those names are marked unclear. Check them against the photo.")
    elif named:
        out["warnings"].append(f"A second reader agreed with all {named} names. "
                               "Still check every row: both readers can make the same mistake.")
    return out


def _first_reading(image_bytes, im, hint_script):
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            return _vision(image_bytes, im, hint_script)
        except ExtractError as e:
            if tesseract_available():
                return _tesseract(image_bytes, im, hint_script, extra_warning=f"{e} Falling back to Tesseract.")
            raise
    return _tesseract(image_bytes, im, hint_script, extra_warning="no API key: used Tesseract, expect many errors")


def extract_rows(image_bytes: bytes, hint_script: str | None = None, second_reader: bool = False) -> dict:
    """second_reader: the caller has checked that this request may use it."""
    if not image_bytes:
        raise ExtractError("No photo was received.")
    cached = _cache_lookup(image_bytes)
    if cached is not None:
        return cached
    if not os.environ.get("ANTHROPIC_API_KEY") and os.environ.get("DEMO_MODE", "1") == "1":
        # Public demo without a key: do not run the slow offline reader on a shared,
        # small server. Only the sample lists (served from the cache above) work.
        raise ExtractError(DEMO_NO_READER)
    im = _open(image_bytes)
    out = _first_reading(image_bytes, im, hint_script)
    if second_reader and out["rows"]:
        out = _with_second_reader(out, im, hint_script)
    return out
