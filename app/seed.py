"""Demo data loader.

Reads seed/postings.json and seed/watches.json (all people are invented).
The module has no database code of its own: `apply(store)` hands the data to
whatever storage object the app passes in. The store needs two methods:

    store.add_posting(posting: dict, photo: bytes, publish: bool) -> int
        posting is one entry of postings.json (site, list_type, photo_date,
        extraction with rows incl. box/quad). When publish is True the store
        saves the rows as published records (no alerts for seeded data);
        when False it saves a draft posting that a volunteer can scan live.
    store.add_watch(token: str, search: dict, contact: str | None) -> None

`python -m app.seed` checks the seed files and prints a summary.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED_DIR = ROOT / "seed"


def load_postings(seed_dir=SEED_DIR):
    return json.loads((Path(seed_dir) / "postings.json").read_text(encoding="utf-8"))


def load_watches(seed_dir=SEED_DIR):
    return json.loads((Path(seed_dir) / "watches.json").read_text(encoding="utf-8"))


def photo_bytes(posting, root=ROOT):
    return (Path(root) / posting["file"]).read_bytes()


def apply(store, seed_dir=SEED_DIR, root=ROOT):
    """Load every posting and watch into `store`. Returns (postings, watches)."""
    n_p = n_w = 0
    for p in load_postings(seed_dir):
        store.add_posting(p, photo_bytes(p, root), bool(p.get("publish")))
        n_p += 1
    for w in load_watches(seed_dir):
        store.add_watch(w["token"], dict(w["search"]), w.get("contact"))
        n_w += 1
    return n_p, n_w


def check(seed_dir=SEED_DIR, root=ROOT):
    """Raise AssertionError if the seed is inconsistent. Returns a summary dict."""
    postings = load_postings(seed_dir)
    rows = 0
    for p in postings:
        data = photo_bytes(p, root)
        assert hashlib.sha256(data).hexdigest() == p["sha256"], p["file"]
        ext = p["extraction"]
        assert ext["engine"] == "cache"
        for r in ext["rows"]:
            x0, y0, x1, y1 = r["box"]
            assert 0 <= x0 < x1 <= ext["image_w"] and 0 <= y0 < y1 <= ext["image_h"], (p["file"], r["row_no"])
            rows += 1
    assert sum(1 for p in postings if not p["publish"]) == 2
    return {"postings": len(postings), "rows": rows,
            "published": sum(1 for p in postings if p["publish"]), "watches": len(load_watches(seed_dir))}


if __name__ == "__main__":
    print(check())
