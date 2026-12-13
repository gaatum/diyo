"""HTTP API. See docs/DESIGN.md section 6 for the contract."""
import io
import json
import os
import re
import time
from datetime import datetime, timezone
from collections import defaultdict, deque

from fastapi import FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps

from . import db, gate, match, second_reader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
VOLUNTEER_CODE = os.environ.get("VOLUNTEER_CODE", "demo")
DEMO_MODE = os.environ.get("DEMO_MODE", "1") == "1"
LIST_TYPES = {"injured", "rescued", "sheltered", "missing", "dead", "unidentified"}
MAX_PHOTO_BYTES = 15 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 60_000_000  # refuse huge images instead of running out of memory
SAMPLES = os.path.join(ROOT, "seed", "img")

app = FastAPI(title="Diyo", docs_url=None, redoc_url=None)


@app.on_event("startup")
def startup():
    db.init(os.environ.get("DB_PATH"))
    if DEMO_MODE and not db.q1("SELECT id FROM postings LIMIT 1"):
        try:
            from . import seed
        except ImportError:
            return
        seed.apply(db.SeedStore())


# ---------- helpers ----------

def require_volunteer(code):
    if code != VOLUNTEER_CODE:
        raise HTTPException(401, "Volunteer code needed")


def abs_path(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def crop_row(photo_path, box, pad=0.45, quad=None):
    img = ImageOps.exif_transpose(Image.open(abs_path(photo_path))).convert("RGB")
    if quad and len(quad) == 4:
        # quad corners: top-left, top-right, bottom-right, bottom-left. Straighten the
        # one row so tilted photos do not bleed into the rows above and below.
        (tlx, tly), (trx, try_), (brx, bry), (blx, bly) = quad
        h = max(bly - tly, bry - try_)
        e = 0.12 * h
        tl, tr = (tlx, tly - e), (trx, try_ - e)
        bl, br = (blx, bly + e), (brx, bry + e)
        w_out = int(max(trx - tlx, brx - blx))
        h_out = int(h + 2 * e)
        out_img = img.transform((max(1, w_out), max(1, h_out)), Image.QUAD,
                                (tl[0], tl[1], bl[0], bl[1], br[0], br[1], tr[0], tr[1]), Image.BICUBIC)
        out = io.BytesIO()
        out_img.save(out, "JPEG", quality=85)
        return out.getvalue()
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    w = max(1, x1 - x0)
    cx0 = max(0, int(x0 - 0.03 * w))
    cx1 = min(img.width, int(x1 + 0.03 * w))
    cy0 = max(0, int(y0 - pad * h))
    cy1 = min(img.height, int(y1 + pad * h))
    out = io.BytesIO()
    img.crop((cx0, cy0, cx1, cy1)).save(out, "JPEG", quality=85)
    return out.getvalue()


def iso(ts):
    d = datetime.fromtimestamp(ts or 0, timezone.utc)
    return f"{d.day} " + d.strftime("%b %Y, %H:%M UTC")  # "%-d" is not supported on Windows


_hits = defaultdict(deque)


def rate_limit(request: Request, bucket: str, limit: int, per: float):
    """Small in-memory limiter so nobody can walk the index by brute force."""
    ip = request.client.host if request.client else "?"
    key = (bucket, ip)
    now = time.time()
    dq = _hits[key]
    while dq and dq[0] < now - per:
        dq.popleft()
    if len(dq) >= limit:
        raise HTTPException(429, "Too many searches. Please wait a few minutes.")
    dq.append(now)


def clean_query(body):
    q = {k: str(body.get(k) or "").strip()[:120] for k in ("name", "age", "sex", "place")}
    if not q["name"]:
        raise HTTPException(400, "Type the name you are looking for.")
    if len([t for t in re.split(r"[\s.,;:/-]+", q["name"]) if t]) < 2:
        raise HTTPException(400, "Type the full name, with both the given name and the family name.")
    if not any(q[k] for k in ("age", "sex", "place")):
        raise HTTPException(400, "Add at least one more detail: age, sex or home area.")
    return q


# ---------- volunteer ----------

@app.post("/api/scan")
def scan(photo: UploadFile = File(...), site: str = Form(...), list_type: str = Form(...),
         photo_date: str = Form(""), hint_script: str = Form(""),
         x_volunteer_code: str = Header(None), x_second_reader_code: str = Header(None)):
    # A plain (not async) route: FastAPI runs it off the event loop, so a slow
    # read never blocks other requests or the health check.
    require_volunteer(x_volunteer_code)
    if list_type not in LIST_TYPES:
        raise HTTPException(400, "Unknown list type")
    data = photo.file.read(MAX_PHOTO_BYTES + 1)
    if not data or len(data) > MAX_PHOTO_BYTES:
        raise HTTPException(400, "Photo missing or larger than 15 MB")
    try:
        from . import extract
    except ImportError:
        raise HTTPException(503, "Extraction is not installed on this server")
    try:
        result = extract.extract_rows(data, hint_script or None,
                                      second_reader=second_reader.authorised(x_second_reader_code))
    except extract.ExtractError as e:
        raise HTTPException(422, str(e))
    except Exception:  # noqa: BLE001
        raise HTTPException(422, "This photo could not be read. Try another photo or enter the rows by hand.")
    up = os.path.join(db.DATA_DIR, "uploads")
    os.makedirs(up, exist_ok=True)
    try:
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    except Exception:  # noqa: BLE001
        raise HTTPException(422, "That file could not be read as a photo. Try taking the picture again.")
    pid = db.create_posting(site.strip()[:200], list_type, photo_date[:10], None, result)
    path = os.path.join(up, f"{pid}.jpg")
    img.save(path, "JPEG", quality=90)
    db.execute("UPDATE postings SET photo_path=? WHERE id=?", (path, pid))
    return {"posting_id": pid, "extraction": result, "photo_url": f"/api/postings/{pid}/photo"}


@app.post("/api/second-reader/read")
def second_reader_read(request: Request, photo: UploadFile = File(...), hint: str = Form("ne"),
                       x_second_reader_code: str = Header(None)):
    """Text from the second reader alone, for testing it. Nothing is stored."""
    rate_limit(request, "second", 60, 3600)
    if not second_reader.authorised(x_second_reader_code):
        raise HTTPException(403, "The second reader is not available")
    data = photo.file.read(MAX_PHOTO_BYTES + 1)
    if not data or len(data) > MAX_PHOTO_BYTES:
        raise HTTPException(400, "Photo missing or larger than 15 MB")
    from . import extract
    if extract._cache_lookup(data) is not None:
        raise HTTPException(400, "This is a stored demo list; it is not read again")
    try:
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
        im.load()
    except Exception:  # noqa: BLE001
        raise HTTPException(422, "That file could not be read as a photo.")
    hints = [h for h in hint.split(",") if h.strip()][:3] or ["ne"]
    try:
        reading = second_reader.read(im, hints)
    except second_reader.SecondReaderError as e:
        raise HTTPException(503, str(e))
    return {"text": reading["text"], "usage": second_reader.usage()}


@app.get("/api/samples")
def samples():
    """Sample list photos a visitor can scan in the public demo (not yet published)."""
    if not DEMO_MODE:
        return {"samples": []}
    try:
        from . import seed
        posts = seed.load_postings()
    except Exception:  # noqa: BLE001
        return {"samples": []}
    out = []
    for p in posts:
        if p.get("publish"):
            continue
        name = os.path.basename(p["file"])
        out.append({"id": p.get("list_id") or name, "file": f"/samples/{name}", "site": p["site"],
                    "list_type": p["list_type"], "photo_date": p.get("photo_date") or ""})
    return {"samples": out}


@app.get("/api/postings/{pid}/photo")
def posting_photo(pid: int, x_volunteer_code: str = Header(None), code: str = ""):
    require_volunteer(x_volunteer_code or code)
    p = db.get_posting(pid)
    if not p or not p["photo_path"]:
        raise HTTPException(404)
    return FileResponse(abs_path(p["photo_path"]), media_type="image/jpeg")


@app.get("/api/postings/{pid}/rowcrop/{i}")
def posting_rowcrop(pid: int, i: int, x_volunteer_code: str = Header(None), code: str = ""):
    require_volunteer(x_volunteer_code or code)
    p = db.get_posting(pid)
    if not p:
        raise HTTPException(404)
    rows = json.loads(p["extraction_json"] or "{}").get("rows", [])
    if i < 0 or i >= len(rows) or not rows[i].get("box"):
        raise HTTPException(404)
    return Response(crop_row(p["photo_path"], rows[i]["box"], quad=rows[i].get("quad")), media_type="image/jpeg")


@app.post("/api/postings/{pid}/publish")
async def publish(pid: int, request: Request, x_volunteer_code: str = Header(None)):
    require_volunteer(x_volunteer_code)
    p = db.get_posting(pid)
    if not p:
        raise HTTPException(404)
    if p["status"] == "published":
        raise HTTPException(409, "Already published")
    body = await request.json()
    if DEMO_MODE:
        # The public demo is shared by every visitor. A sample list that someone
        # already published is not added twice: duplicates would show the same
        # person twice in search. Point to what the first publish did instead.
        earlier = db.published_sample(p)
        if earlier:
            db.execute("UPDATE postings SET status='duplicate' WHERE id=?", (pid,))
            return {"published": earlier["id"], "already": True, **db.posting_summary(earlier["id"])}
    rows = body.get("rows") or []
    if not rows:
        raise HTTPException(400, "No rows to publish")
    unchecked = [r.get("row_no") or str(i + 1) for i, r in enumerate(rows) if r.get("checked") is not True]
    if unchecked:
        raise HTTPException(400, f"Check every row against the photo first (unchecked: {', '.join(unchecked[:10])})")
    res = db.publish_posting(pid, rows)
    return {"published": pid, **res}


# ---------- families ----------

@app.post("/api/search")
async def search(request: Request):
    rate_limit(request, "search", 30, 3600)
    q = clean_query(await request.json())
    ids = db.search(q)
    return {"matches": [gate.public_view(db.get_match(m)) for m in ids]}


@app.post("/api/watch")
async def watch(request: Request):
    rate_limit(request, "watch", 10, 3600)
    body = await request.json()
    q = clean_query(body)
    token = db.create_watch(q, (body.get("contact") or "").strip()[:200] or None)
    return {"token": token, "watch_url": f"/watch.html#{token}"}


@app.get("/api/watch/{token}")
def watch_get(token: str):
    w = db.q1("SELECT * FROM watches WHERE token=?", (token,))
    if not w:
        raise HTTPException(404, "This saved search does not exist")
    rows = db.q("SELECT id, created_at, seen FROM matches WHERE watch_id=? ORDER BY created_at DESC", (w["id"],))
    alerts = []
    for r in rows:
        v = gate.public_view(db.get_match(r["id"]))
        v["found_at"] = iso(r["created_at"])
        v["seen"] = bool(r["seen"])
        alerts.append(v)
    return {"search": json.loads(w["query_json"]), "created_at": iso(w["created_at"]), "alerts": alerts}


@app.post("/api/match/{mid}/check")
async def match_check(mid: str, request: Request):
    rate_limit(request, "check", 40, 3600)
    body = await request.json()
    status, out = gate.check(mid, str(body.get("answer") or "")[:120])
    return JSONResponse(out, status_code=status)


@app.get("/api/match/{mid}/crop")
def match_crop(mid: str, k: str = ""):
    row = db.get_match(mid)
    if not row or not row["reveal_key"] or k != row["reveal_key"] or gate.is_minor(row):
        raise HTTPException(403)
    box = json.loads(row["box_json"] or "null")
    if not box:
        raise HTTPException(404)
    quad = json.loads(row["quad_json"] or "null")
    return Response(crop_row(row["photo_path"], box, quad=quad), media_type="image/jpeg")


@app.get("/api/stats")
def stats():
    return db.stats()


@app.get("/api/health")
def health():
    return {"ok": True, "vision": bool(os.environ.get("ANTHROPIC_API_KEY")), "demo": DEMO_MODE,
            "second_reader": second_reader.configured()}


def _sample_files():
    """File names of the demo lists that are not yet published. Published lists are never served whole."""
    try:
        from . import seed
        return {os.path.basename(p["file"]) for p in seed.load_postings() if not p.get("publish")}
    except Exception:  # noqa: BLE001
        return set()


@app.get("/samples/{name}")
def sample_file(name: str):
    if not DEMO_MODE or name not in _sample_files():
        raise HTTPException(404)
    path = os.path.join(SAMPLES, name)
    if not os.path.isfile(path):
        raise HTTPException(404)
    return FileResponse(path)


if os.path.isdir(STATIC):
    app.mount("/", StaticFiles(directory=STATIC, html=True), name="static")
