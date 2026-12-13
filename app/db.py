"""SQLite storage and the operations that change it.

Public functions used by other modules (seed.py uses these too):
    init(path=None)
    create_posting(site, list_type, photo_date, photo_path, extraction) -> int
    publish_posting(posting_id, rows) -> dict(records=int, alerts_created=int)
    create_watch(query: dict, contact: str | None) -> str  (token)
"""
import json
import os
import secrets
import sqlite3
import threading
import time

from . import match

DATA_DIR = os.environ.get("DATA_DIR", os.path.join(os.path.dirname(os.path.dirname(__file__)), "data"))
_lock = threading.RLock()
_conn = None

SCHEMA = """
CREATE TABLE IF NOT EXISTS postings (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  site TEXT NOT NULL, list_type TEXT NOT NULL, photo_date TEXT,
  photo_path TEXT, status TEXT NOT NULL DEFAULT 'draft',
  extraction_json TEXT, notice TEXT, created_at REAL, published_at REAL
);
CREATE TABLE IF NOT EXISTS records (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  posting_id INTEGER NOT NULL REFERENCES postings(id),
  row_no TEXT, name TEXT NOT NULL, age TEXT, sex TEXT, place TEXT, note TEXT,
  box_json TEXT, quad_json TEXT, created_at REAL
);
CREATE TABLE IF NOT EXISTS watches (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  token TEXT UNIQUE NOT NULL, query_json TEXT NOT NULL, contact TEXT, created_at REAL
);
CREATE TABLE IF NOT EXISTS matches (
  id TEXT PRIMARY KEY,
  record_id INTEGER NOT NULL REFERENCES records(id),
  watch_id INTEGER REFERENCES watches(id),
  query_json TEXT NOT NULL,
  confidence REAL, why_json TEXT,
  tries INTEGER NOT NULL DEFAULT 0,
  reveal_key TEXT, seen INTEGER NOT NULL DEFAULT 0, created_at REAL,
  UNIQUE(record_id, watch_id)
);
CREATE TABLE IF NOT EXISTS wrong_answers (
  record_id INTEGER NOT NULL REFERENCES records(id), at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS wrong_answers_record ON wrong_answers(record_id, at);
"""


def init(path=None):
    global _conn
    path = path or os.path.join(DATA_DIR, "diyo.db")
    if path != ":memory:":
        os.makedirs(os.path.dirname(path), exist_ok=True)
    _conn = sqlite3.connect(path, check_same_thread=False)
    _conn.row_factory = sqlite3.Row
    _conn.executescript(SCHEMA)
    _conn.commit()
    return _conn


def conn():
    if _conn is None:
        init()
    return _conn


def q(sql, args=()):
    with _lock:
        return conn().execute(sql, args).fetchall()


def q1(sql, args=()):
    rows = q(sql, args)
    return rows[0] if rows else None


def execute(sql, args=()):
    with _lock:
        cur = conn().execute(sql, args)
        conn().commit()
        return cur.lastrowid


def create_posting(site, list_type, photo_date, photo_path, extraction):
    return execute(
        "INSERT INTO postings(site, list_type, photo_date, photo_path, extraction_json, created_at) VALUES (?,?,?,?,?,?)",
        (site, list_type, photo_date, photo_path, json.dumps(extraction, ensure_ascii=False), time.time()))


def get_posting(posting_id):
    return q1("SELECT * FROM postings WHERE id=?", (posting_id,))


def _sample_id(posting):
    try:
        return (json.loads(posting["extraction_json"] or "{}") or {}).get("sample")
    except (TypeError, ValueError):
        return None


def published_sample(posting):
    """The published posting of the same demo sample list, if there is one."""
    sid = _sample_id(posting)
    if not sid:
        return None
    for other in q("SELECT * FROM postings WHERE status='published' AND id<>?", (posting["id"],)):
        if _sample_id(other) == sid:
            return other
    return None


def posting_summary(posting_id):
    """Records on a published posting, and how many saved searches it alerted."""
    n = q1("SELECT COUNT(*) AS n FROM records WHERE posting_id=? AND name<>''", (posting_id,))["n"]
    a = q1("SELECT COUNT(DISTINCT m.watch_id) AS n FROM matches m JOIN records r ON r.id=m.record_id "
           "WHERE r.posting_id=? AND m.watch_id IS NOT NULL", (posting_id,))["n"]
    return {"records": n, "alerts_created": a}


def record_dict(r):
    return {"name": r["name"], "age": r["age"], "sex": r["sex"], "place": r["place"]}


def new_match_id():
    return "m_" + secrets.token_hex(8)


def publish_posting(posting_id, rows, alerts=True):
    """Store checked rows as records and run every saved search against them."""
    now = time.time()
    with _lock:
        c = conn()
        new_ids = []
        for r in rows:
            name = (r.get("name") or "").strip()
            if not name and not (r.get("note") or "").strip():
                continue  # unnamed rows are kept only if they describe someone (e.g. unidentified bodies)
            cur = c.execute(
                "INSERT INTO records(posting_id,row_no,name,age,sex,place,note,box_json,quad_json,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (posting_id, str(r.get("row_no") or ""), name, r.get("age") or "", r.get("sex") or "",
                 r.get("place") or "", r.get("note") or "", json.dumps(r.get("box")), json.dumps(r.get("quad")), now))
            if name:
                new_ids.append(cur.lastrowid)
        c.execute("UPDATE postings SET status='published', published_at=? WHERE id=?", (now, posting_id))
        c.commit()
    n_records = len(new_ids)
    if not alerts:
        return {"records": n_records, "alerts_created": 0}
    alerts = 0
    watches = q("SELECT * FROM watches")
    for rid in new_ids:
        rec = q1("SELECT * FROM records WHERE id=?", (rid,))
        for w in watches:
            query = json.loads(w["query_json"])
            conf, why = match.score(query, record_dict(rec))
            if conf >= match.THRESHOLD:
                try:
                    execute("INSERT INTO matches(id,record_id,watch_id,query_json,confidence,why_json,created_at) VALUES (?,?,?,?,?,?,?)",
                            (new_match_id(), rid, w["id"], w["query_json"], conf, json.dumps(why, ensure_ascii=False), now))
                    alerts += 1
                except sqlite3.IntegrityError:
                    pass
    return {"records": n_records, "alerts_created": alerts}


def create_watch(query, contact=None, token=None, backfill=True):
    token = token or "w_" + secrets.token_urlsafe(12)
    wid = execute("INSERT INTO watches(token, query_json, contact, created_at) VALUES (?,?,?,?)",
                  (token, json.dumps(query, ensure_ascii=False), contact, time.time()))
    # a new watch also sees every list already published
    now = time.time()
    existing = q("SELECT r.* FROM records r JOIN postings p ON p.id=r.posting_id WHERE p.status='published' AND r.name<>''") if backfill else []
    for rec in existing:
        conf, why = match.score(query, record_dict(rec))
        if conf >= match.THRESHOLD:
            execute("INSERT OR IGNORE INTO matches(id,record_id,watch_id,query_json,confidence,why_json,created_at,seen) VALUES (?,?,?,?,?,?,?,1)",
                    (new_match_id(), rec["id"], wid, json.dumps(query, ensure_ascii=False), conf, json.dumps(why, ensure_ascii=False), now))
    return token


def search(query, limit=6):
    """Ad-hoc search over published records; stores match rows so the gate can use them."""
    found = []
    for rec in q("SELECT r.* FROM records r JOIN postings p ON p.id=r.posting_id WHERE p.status='published' AND r.name<>''"):
        conf, why = match.score(query, record_dict(rec))
        if conf >= match.THRESHOLD:
            found.append((conf, why, rec))
    found.sort(key=lambda t: -t[0])
    out = []
    now = time.time()
    for conf, why, rec in found[:limit]:
        mid = new_match_id()
        execute("INSERT INTO matches(id,record_id,watch_id,query_json,confidence,why_json,created_at,seen) VALUES (?,?,?,?,?,?,?,1)",
                (mid, rec["id"], None, json.dumps(query, ensure_ascii=False), conf, json.dumps(why, ensure_ascii=False), now))
        out.append(mid)
    return out


def get_match(mid):
    return q1("""SELECT m.*, r.name AS r_name, r.age AS r_age, r.sex AS r_sex, r.place AS r_place, r.box_json, r.quad_json, r.row_no,
                 p.site, p.notice, p.list_type, p.photo_date, p.photo_path, p.id AS posting_id
                 FROM matches m JOIN records r ON r.id=m.record_id JOIN postings p ON p.id=r.posting_id WHERE m.id=?""", (mid,))


def stats():
    return {
        "postings": q1("SELECT COUNT(*) n FROM postings WHERE status='published'")["n"],
        "records": q1("SELECT COUNT(*) n FROM records")["n"],
        "sites": q1("SELECT COUNT(DISTINCT site) n FROM postings WHERE status='published'")["n"],
    }


class SeedStore:
    """Adapter that app/seed.py writes demo data through."""

    def add_posting(self, posting, photo, publish):
        if not publish:
            return None  # drafts are created live when a volunteer scans the photo
        pid = create_posting(posting["site"], posting["list_type"], posting.get("photo_date"),
                             posting["file"], posting["extraction"])
        if posting.get("notice"):
            execute("UPDATE postings SET notice=? WHERE id=?", (posting["notice"], pid))
        rows = [dict(r, checked=True) for r in posting["extraction"].get("rows", [])]
        publish_posting(pid, rows, alerts=False)
        return pid

    def add_watch(self, token, search, contact):
        # demo watches start empty: the story is that nothing had been found yet
        create_watch(search, contact, token=token, backfill=False)
