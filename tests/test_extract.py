import hashlib
import io
import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app import extract  # noqa: E402
from app.extract import ExtractError, extract_rows  # noqa: E402

SAMPLE = next((ROOT / "eval" / "samples" / "normal" / "img").glob("*.jpg"))


@pytest.fixture(autouse=True)
def no_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("DEMO_MODE", "0")


def test_demo_without_key_reads_only_samples(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "1")
    monkeypatch.setattr(extract, "SEED_FILE", Path("/nonexistent"))
    called = []
    monkeypatch.setattr(extract, "_tesseract", lambda *a, **k: called.append(1))
    with pytest.raises(ExtractError) as e:
        extract_rows(SAMPLE.read_bytes())
    assert "sample" in str(e.value) and not called


def test_hint_script_names_from_the_form():
    for v in ("devanagari", "tamil", "telugu", "latin"):
        assert v in extract.LANGS


def test_cache_hit(tmp_path, monkeypatch):
    data = SAMPLE.read_bytes()
    seed = tmp_path / "postings.json"
    seed.write_text(json.dumps([{"sha256": hashlib.sha256(data).hexdigest(), "extraction": {
        "engine": "cache", "model": None, "image_w": 1, "image_h": 1, "title": "t",
        "list_date": None, "rows": [{"row_no": "1", "name": "मीना", "age": "२७", "sex": "म",
                                     "place": "", "note": "", "box": None, "unclear": []}],
        "warnings": []}}]), encoding="utf-8")
    monkeypatch.setattr(extract, "SEED_FILE", seed)
    out = extract_rows(data)
    assert out["engine"] == "cache" and out["rows"][0]["name"] == "मीना"


def test_no_key_no_tesseract_is_clear_error(monkeypatch):
    monkeypatch.setattr(extract, "SEED_FILE", Path("/nonexistent"))
    monkeypatch.setattr(extract, "tesseract_available", lambda: False)
    with pytest.raises(ExtractError) as e:
        extract_rows(SAMPLE.read_bytes())
    assert "API" in str(e.value)


def test_bad_image():
    with pytest.raises(ExtractError):
        extract_rows(b"not an image")
    with pytest.raises(ExtractError):
        extract_rows(b"")


@pytest.mark.skipif(shutil.which("tesseract") is None, reason="tesseract not installed")
def test_tesseract_path(monkeypatch):
    monkeypatch.setattr(extract, "SEED_FILE", Path("/nonexistent"))
    out = extract_rows(SAMPLE.read_bytes(), "deva")
    assert out["engine"] == "tesseract"
    assert out["rows"] and all(r["box"] for r in out["rows"])
    assert any("Tesseract" in w or "no API key" in w for w in out["warnings"])


def _fake_client(payload, stop="end_turn"):
    resp = SimpleNamespace(stop_reason=stop, model="m", content=[SimpleNamespace(type="text", text=json.dumps(payload))])
    create = lambda **kw: resp  # noqa: E731
    return SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(create=create)))


def test_vision_scales_boxes(monkeypatch):
    from PIL import Image
    big = Image.new("RGB", (5152, 2000), "white")
    buf = io.BytesIO()
    big.save(buf, "JPEG")
    monkeypatch.setattr(extract, "SEED_FILE", Path("/nonexistent"))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    payload = {"title": "T", "list_date": None, "rows": [
        {"row_no": "1", "name": "A", "age": "3", "sex": "F", "place": "P", "note": "",
         "box": [10, 20, 1000, 60], "unclear": ["age", "bogus"]}]}
    import anthropic
    monkeypatch.setattr(anthropic, "Anthropic", lambda **kw: _fake_client(payload))
    out = extract_rows(buf.getvalue())
    assert out["engine"] == "vision"
    r = out["rows"][0]
    assert r["unclear"] == ["age"]
    # long edge 5152 -> 2576, so boxes double
    assert r["box"] == [20, 40, 2000, 120]


def test_vision_refusal(monkeypatch):
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (100, 100), "white").save(buf, "PNG")
    monkeypatch.setattr(extract, "SEED_FILE", Path("/nonexistent"))
    monkeypatch.setattr(extract, "tesseract_available", lambda: False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    import anthropic
    monkeypatch.setattr(anthropic, "Anthropic", lambda **kw: _fake_client({}, stop="refusal"))
    with pytest.raises(ExtractError):
        extract_rows(buf.getvalue())


def test_prompt_guides_nepali_reading(monkeypatch):
    sent = {}

    def create(**kw):
        sent.update(kw)
        return SimpleNamespace(stop_reason="end_turn", model="m", content=[
            SimpleNamespace(type="text", text=json.dumps({"title": "", "list_date": None, "rows": []}))])

    client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(create=create)))
    extract._call_model(client, "m", "", None)
    text = sent["messages"][0]["content"][1]["text"]
    assert "Bikram Sambat" in text and "never fill a gap with a name" in text


@pytest.mark.parametrize("age,flag", [
    ("६३", False), ("63", False), ("६३ वर्ष", False), ("", False),
    ("६3", True), ("२००", True), ("अज्ञात", True), ("?", True)])
def test_impossible_ages_are_marked_unclear(age, flag):
    row = {"name": "के. सेल्भम", "age": age, "unclear": []}
    extract._check_row(row)
    assert ("age" in row["unclear"]) is flag


def test_digits_in_a_name_are_marked_unclear():
    row = {"name": "राम ३", "age": "", "unclear": []}
    assert extract._check_row(row) == ["name"]


def test_list_date_year_check():
    assert extract._check_date("२०८३/०८/१२") is None
    assert extract._check_date("2026-12-12") is None
    assert extract._check_date(None) is None
    assert "year" in extract._check_date("३०८३ चैत")


def test_vision_rows_are_checked(monkeypatch):
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (400, 200), "white").save(buf, "PNG")
    monkeypatch.setattr(extract, "SEED_FILE", Path("/nonexistent"))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    payload = {"title": "T", "list_date": "२०८३", "rows": [
        {"row_no": "1", "name": "मीना", "age": "२७", "sex": "म", "place": "", "note": "", "box": None, "unclear": []},
        {"row_no": "2", "name": "राम", "age": "६००", "sex": "पु", "place": "", "note": "", "box": None, "unclear": []}]}
    import anthropic
    monkeypatch.setattr(anthropic, "Anthropic", lambda **kw: _fake_client(payload))
    out = extract_rows(buf.getvalue())
    assert out["rows"][0]["unclear"] == [] and out["rows"][1]["unclear"] == ["age"]
    assert any("1 of 2 rows" in w for w in out["warnings"])


def test_cached_reading_is_not_changed(tmp_path, monkeypatch):
    data = SAMPLE.read_bytes()
    seed = tmp_path / "postings.json"
    seed.write_text(json.dumps([{"sha256": hashlib.sha256(data).hexdigest(), "extraction": {
        "engine": "cache", "model": None, "image_w": 1, "image_h": 1, "title": "t", "list_date": None,
        "rows": [{"row_no": "1", "name": "मीना", "age": "९९९", "sex": "", "place": "", "note": "",
                  "box": None, "unclear": []}], "warnings": []}}]), encoding="utf-8")
    monkeypatch.setattr(extract, "SEED_FILE", seed)
    out = extract_rows(data)
    assert out["rows"][0]["unclear"] == [] and out["warnings"] == []
