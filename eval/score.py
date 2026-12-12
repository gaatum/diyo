"""Score OCR output against the hidden answer key.

Usage:
  python score.py TRUTH_JSON tesseract IMG_DIR      # runs Tesseract, scores it
  python score.py TRUTH_JSON rows ROWS_JSON         # scores structured rows from a vision model

ROWS_JSON format: {"list00.jpg": [{"name":..,"age":..,"sex":..,"place":..}, ...], ...}

Metrics per image:
  name_found   share of true names that appear exactly (after Unicode NFC, whitespace squash)
  name_cer     mean character error rate of the best-aligned output for each true name
  age_ok/sex_ok/place_cer (structured rows only, rows matched by best name alignment)
"""
import json
import subprocess
import sys
import unicodedata

from rapidfuzz.distance import Levenshtein

DEVA = str.maketrans("०१२३४५६७८९", "0123456789")
LANG = {"deva": "nep", "tam": "tam", "tel": "tel", "latn": "eng"}


def norm(s):
    s = unicodedata.normalize("NFC", s or "").translate(DEVA)
    s = s.replace("‌", "").replace("‍", "")
    return " ".join(s.split()).strip().lower()


def best_cer(target, candidates):
    """Lowest CER of target against any substring window of any candidate line."""
    t = norm(target)
    best = 1.0
    for c in candidates:
        c = norm(c)
        if not c:
            continue
        if t in c:
            return 0.0
        L = len(t)
        for w in range(max(1, L - 3), L + 4):
            for i in range(0, max(1, len(c) - w + 1)):
                d = Levenshtein.distance(t, c[i:i + w]) / max(1, L)
                if d < best:
                    best = d
    return min(best, 1.0)


def score_text(truth_rows, lines):
    cers = [best_cer(r["name"], lines) for r in truth_rows]
    return {
        "name_found": sum(c == 0 for c in cers) / len(cers),
        "name_cer": sum(cers) / len(cers),
    }


def score_rows(truth_rows, out_rows):
    lines = [o.get("name", "") for o in out_rows]
    base = score_text(truth_rows, lines)
    age_ok = sex_ok = 0
    place_cer = []
    for ti, r in enumerate(truth_rows):
        # match to the output row with the closest name; ties (repeated names) go to the nearest position
        best, bo = (9e9, 9e9), None
        for oi, o in enumerate(out_rows):
            d = (Levenshtein.distance(norm(r["name"]), norm(o.get("name", ""))), abs(oi - ti))
            if d < best:
                best, bo = d, o
        if bo is None:
            place_cer.append(1.0)
            continue
        age_ok += norm(str(bo.get("age", ""))) == norm(r["age"])
        sex_ok += norm(bo.get("sex", "")) == norm(r["sex"])
        place_cer.append(min(1.0, Levenshtein.distance(norm(r["place"]), norm(bo.get("place", ""))) / max(1, len(norm(r["place"])))))
    n = len(truth_rows)
    base.update({"age_ok": age_ok / n, "sex_ok": sex_ok / n, "place_cer": sum(place_cer) / n,
                 "row_count": f"{len(out_rows)}/{n}"})
    return base


def main():
    truth = json.load(open(sys.argv[1], encoding="utf-8"))
    mode = sys.argv[2]
    results = []
    if mode == "tesseract":
        img_dir = sys.argv[3]
        for t in truth:
            # optimistic baseline: best of two page-segmentation modes per image
            best = None
            for psm in ("4", "6"):
                txt = subprocess.run(["tesseract", f"{img_dir}/{t['file']}", "-", "-l", LANG[t["script"]], "--psm", psm],
                                     capture_output=True, text=True).stdout
                r = score_text(t["rows"], txt.splitlines())
                if best is None or r["name_cer"] < best["name_cer"]:
                    best = r
            results.append((t, best))
    else:
        out = json.load(open(sys.argv[3], encoding="utf-8"))
        for t in truth:
            if t["file"] in out:
                results.append((t, score_rows(t["rows"], out[t["file"]])))
    tot_rows = 0
    agg = {}
    for t, r in results:
        label = f"{t['file']} {t['script']:<4} {t['style']:<5} {t['condition']:<4} sev={t['severity']}"
        print(label, " ".join(f"{k}={v:.2f}" if isinstance(v, float) else f"{k}={v}" for k, v in r.items()))
        for k, v in r.items():
            if isinstance(v, float):
                agg.setdefault(k, []).append(v)
        tot_rows += len(t["rows"])
    print("ALL", tot_rows, "rows:", " ".join(f"{k}={sum(v)/len(v):.3f}" for k, v in agg.items()))


if __name__ == "__main__":
    main()
