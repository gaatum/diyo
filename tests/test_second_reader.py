import hashlib
import io
import json
import os
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DEMO_MODE", "0")
os.environ.setdefault("DB_PATH", ":memory:")

from fastapi.testclient import TestClient  # noqa: E402

from app import db, extract, main, second_reader  # noqa: E402

CODE = "test-second-code-123"
H = {"X-Second-Reader-Code": CODE}


def jpeg(w=600, h=300):
    buf = io.BytesIO()
    Image.new("RGB", (w, h), "white").save(buf, "JPEG")
    return buf.getvalue()


def vision_reply(words):
    """A Vision API answer with one word per (text, x0, y0, x1, y1)."""
    ws = [{"symbols": [{"text": c} for c in t],
           "boundingBox": {"vertices": [{"x": x0, "y": y0}, {"x": x1, "y": y0},
                                        {"x": x1, "y": y1}, {"x": x0, "y": y1}]}}
          for t, x0, y0, x1, y1 in words]
    return {"responses": [{"fullTextAnnotation": {
        "text": " ".join(w[0] for w in words),
        "pages": [{"blocks": [{"paragraphs": [{"words": ws}]}]}]}}]}


@pytest.fixture(autouse=True)
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_VISION_API_KEY", "fake-key")
    monkeypatch.setenv("SECOND_READER_CODE", CODE)
    monkeypatch.setenv("VOLUNTEER_CODE", "demo")
    monkeypatch.setenv("DEMO_MODE", "0")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_VISION_DAILY_CAP", raising=False)
    monkeypatch.delenv("GOOGLE_VISION_MONTHLY_CAP", raising=False)
    monkeypatch.setattr(db, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(extract, "SEED_FILE", Path("/nonexistent"))
    calls = []

    def fake_post(body):
        calls.append(body)
        return 200, vision_reply([("मीना", 10, 10, 80, 40), ("राम", 10, 60, 80, 90)])
    monkeypatch.setattr(second_reader, "_post", fake_post)
    return calls


def test_off_without_key_or_with_weak_code(monkeypatch):
    assert second_reader.authorised(CODE)
    assert not second_reader.authorised("wrong-code-12345")
    assert not second_reader.authorised(None)
    monkeypatch.setenv("SECOND_READER_CODE", "demo")
    assert not second_reader.configured()  # same as the public volunteer code
    monkeypatch.setenv("SECOND_READER_CODE", "short")
    assert not second_reader.configured()
    monkeypatch.setenv("SECOND_READER_CODE", CODE)
    monkeypatch.delenv("GOOGLE_VISION_API_KEY")
    assert not second_reader.authorised(CODE)


def test_daily_cap_stops_calls(env, monkeypatch):
    monkeypatch.setenv("GOOGLE_VISION_DAILY_CAP", "2")
    im = Image.new("RGB", (100, 100), "white")
    second_reader.read(im)
    second_reader.read(im)
    with pytest.raises(second_reader.SecondReaderError):
        second_reader.read(im)
    assert len(env) == 2
    assert second_reader.usage()["today"] == 2


def test_monthly_cap_stops_calls(env, monkeypatch):
    monkeypatch.setenv("GOOGLE_VISION_MONTHLY_CAP", "1")
    im = Image.new("RGB", (100, 100), "white")
    second_reader.read(im)
    with pytest.raises(second_reader.SecondReaderError):
        second_reader.read(im)
    assert len(env) == 1


def test_compare_flags_only_the_row_that_differs():
    reading = second_reader.read(Image.new("RGB", (200, 100), "white"))
    rows = [{"name": "मीना", "box": [0, 0, 200, 50], "unclear": []},
            {"name": "श्याम", "box": [0, 50, 200, 100], "unclear": []}]
    assert second_reader.compare(rows, reading) == 1
    assert rows[0]["second_agrees"] is True and rows[0]["unclear"] == []
    assert rows[1]["second_agrees"] is False and rows[1]["unclear"] == ["name"]
    assert rows[1]["second_reading"] == "राम"


def test_extract_adds_second_reader_flags(env, monkeypatch):
    def fake_first(image_bytes, im, hint):
        out = extract._empty("tesseract", None, im, [])
        out["rows"] = [{"row_no": "1", "name": "मीना", "age": "", "sex": "", "place": "", "note": "",
                        "box": [0, 0, 200, 50], "unclear": []},
                       {"row_no": "2", "name": "श्याम", "age": "", "sex": "", "place": "", "note": "",
                        "box": [0, 50, 200, 100], "unclear": []}]
        return out
    monkeypatch.setattr(extract, "_first_reading", fake_first)
    out = extract.extract_rows(jpeg(), second_reader=True)
    assert out["second_reader"] == "google-vision" and len(env) == 1
    assert [r["second_agrees"] for r in out["rows"]] == [True, False]
    assert any("disagreed" in w for w in out["warnings"])
    # without permission for this request, no call
    out = extract.extract_rows(jpeg(), second_reader=False)
    assert "second_reader" not in out and len(env) == 1


def test_failed_call_is_a_warning_not_an_error(env, monkeypatch):
    monkeypatch.setattr(second_reader, "_post", lambda body: (403, {"error": {"message": "key=SECRET"}}))
    monkeypatch.setattr(extract, "_first_reading", lambda b, im, h: {
        **extract._empty("tesseract", None, im, []),
        "rows": [{"row_no": "1", "name": "मीना", "box": None, "unclear": []}]})
    out = extract.extract_rows(jpeg(), second_reader=True)
    assert out["rows"][0]["unclear"] == []
    assert any("HTTP 403" in w for w in out["warnings"])
    assert "SECRET" not in json.dumps(out)


def test_keyless_demo_and_cached_lists_never_call(env, monkeypatch, tmp_path):
    monkeypatch.setenv("DEMO_MODE", "1")
    with pytest.raises(extract.ExtractError):
        extract.extract_rows(jpeg(), second_reader=True)
    data = jpeg(320, 200)
    seed = tmp_path / "postings.json"
    seed.write_text(json.dumps([{"sha256": hashlib.sha256(data).hexdigest(), "extraction": {
        "rows": [{"name": "मीना", "box": None, "unclear": []}], "warnings": []}}]), encoding="utf-8")
    monkeypatch.setattr(extract, "SEED_FILE", seed)
    assert extract.extract_rows(data, second_reader=True)["engine"] == "cache"
    assert env == []


def test_read_endpoint_needs_the_second_reader_code(env):
    db.init(":memory:")
    c = TestClient(main.app)
    f = {"photo": ("x.jpg", jpeg(), "image/jpeg")}
    assert c.post("/api/second-reader/read", files=f).status_code == 403
    assert c.post("/api/second-reader/read", files=f, headers={"X-Second-Reader-Code": "demo"}).status_code == 403
    assert env == []
    r = c.post("/api/second-reader/read", files=f, headers=H)
    assert r.status_code == 200 and "मीना" in r.json()["text"]
    assert r.json()["usage"]["today"] == 1
    assert c.get("/api/health").json()["second_reader"] is True
