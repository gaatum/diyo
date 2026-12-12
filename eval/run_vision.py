"""Run extraction over a folder of images and write rows JSON for eval/score.py.

Usage:
  python eval/run_vision.py TRUTH_JSON IMG_DIR [OUT_JSON]
  python eval/run_vision.py TRUTH_JSON IMG_FILE [OUT_JSON]

OUT_JSON defaults to vision_rows.json next to TRUTH_JSON. Needs
ANTHROPIC_API_KEY for the vision model; without it, Tesseract is used and
the output is labelled as such. Prints the score when done.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.extract import ExtractError, extract_rows  # noqa: E402


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    truth_path, target = Path(argv[1]), Path(argv[2])
    out_path = Path(argv[3]) if len(argv) > 3 else truth_path.parent / "vision_rows.json"
    truth = json.loads(truth_path.read_text(encoding="utf-8"))
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("No ANTHROPIC_API_KEY: using Tesseract fallback (poor accuracy).", file=sys.stderr)
    out = {}
    for t in truth:
        img = target if target.is_file() else target / t["file"]
        if target.is_file() and img.name != t["file"]:
            continue
        if not img.exists():
            print(f"skip {t['file']}: not found", file=sys.stderr)
            continue
        try:
            res = extract_rows(img.read_bytes(), t.get("script"))
        except ExtractError as e:
            print(f"{t['file']}: {e}", file=sys.stderr)
            continue
        out[t["file"]] = res["rows"]
        print(f"{t['file']}: {len(res['rows'])} rows via {res['engine']}", file=sys.stderr)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    if out:
        subprocess.run([sys.executable, str(ROOT / "eval" / "score.py"), str(truth_path), "rows", str(out_path)])
    return 0 if out else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
