import json
import os

import pytest
from PIL import Image

os.environ["DEMO_MODE"] = "0"
os.environ["DB_PATH"] = ":memory:"

from fastapi.testclient import TestClient  # noqa: E402

from app import db, main  # noqa: E402

V = {"X-Volunteer-Code": "demo"}

ROWS = [
    {"row_no": "1", "name": "मीना अधिकारी", "age": "२७", "sex": "म", "place": "कास्की, पोखरा-१२", "box": [10, 100, 900, 140], "checked": True},
    {"row_no": "2", "name": "राम थापा", "age": "४०", "sex": "पु", "place": "रसुवा, कालिका-५", "box": [10, 150, 900, 190], "checked": True},
    {"row_no": "3", "name": "निमा घले", "age": "१२", "sex": "म", "place": "रसुवा, उत्तरगया-२", "box": [10, 200, 900, 240], "checked": True},
]


@pytest.fixture()
def client(tmp_path):
    db.init(":memory:")
    photo = tmp_path / "p.jpg"
    Image.new("RGB", (1000, 400), "white").save(photo)
    c = TestClient(main.app)
    pid = db.create_posting("Teaching Hospital, Maharajgunj", "injured", "2026-08-29", str(photo), {"rows": ROWS})
    c.pid = pid
    return c


def publish(c, rows=ROWS):
    return c.post(f"/api/postings/{c.pid}/publish", json={"rows": rows}, headers=V)


def test_publish_refuses_unchecked(client):
    rows = [dict(r) for r in ROWS]
    rows[1]["checked"] = False
    r = publish(client, rows)
    assert r.status_code == 400
    assert publish(client).status_code == 200


def test_publish_needs_code(client):
    r = client.post(f"/api/postings/{client.pid}/publish", json={"rows": ROWS})
    assert r.status_code == 401


def test_search_needs_two_fields(client):
    publish(client)
    assert client.post("/api/search", json={"name": "Meena"}).status_code == 400


def test_search_leaks_nothing_before_check(client):
    publish(client)
    r = client.post("/api/search", json={"name": "Meena Adhikari", "age": "28"})
    assert r.status_code == 200
    m = r.json()["matches"]
    assert len(m) == 1
    blob = json.dumps(r.json(), ensure_ascii=False)
    for secret in ("Teaching", "मीना", "Pokhara", "पोखरा", "photo", "crop"):
        assert secret not in blob
    assert m[0]["check_question"].startswith("What is their home")


def test_gate_reveal_and_crop(client):
    publish(client)
    mid = client.post("/api/search", json={"name": "Meena Adhikari", "age": "28"}).json()["matches"][0]["match_id"]
    assert client.get(f"/api/match/{mid}/crop").status_code == 403
    r = client.post(f"/api/match/{mid}/check", json={"answer": "Pokhara 12"}).json()
    assert r["ok"] is True
    assert r["reveal"]["site"].startswith("Teaching")
    assert client.get(r["reveal"]["crop_url"]).status_code == 200


def test_gate_locks_after_three(client):
    publish(client)
    mid = client.post("/api/search", json={"name": "Meena Adhikari", "age": "28"}).json()["matches"][0]["match_id"]
    for _ in range(3):
        assert client.post(f"/api/match/{mid}/check", json={"answer": "Biratnagar"}).json()["ok"] is False
    r = client.post(f"/api/match/{mid}/check", json={"answer": "Pokhara 12"}).json()
    assert r["ok"] is False and r.get("locked")


def test_minor_never_revealed(client):
    publish(client)
    m = client.post("/api/search", json={"name": "Nima Ghale", "sex": "F"}).json()["matches"][0]
    assert m["minor"] is True and m["check_question"] is None
    r = client.post(f"/api/match/{m['match_id']}/check", json={"answer": "Uttargaya"}).json()
    assert r["ok"] is False and r["minor"] is True


def test_watch_alert_on_publish(client):
    tok = client.post("/api/watch", json={"name": "Ram Thapa", "place": "Rasuwa"}).json()["token"]
    assert client.get(f"/api/watch/{tok}").json()["alerts"] == []
    res = publish(client).json()
    assert res["alerts_created"] == 1
    alerts = client.get(f"/api/watch/{tok}").json()["alerts"]
    assert len(alerts) == 1 and alerts[0]["seen"] is False


def test_wrong_person_not_strong(client):
    publish(client)
    m = client.post("/api/search", json={"name": "Ram Tamang", "place": "Rasuwa"}).json()["matches"]
    assert all(x["band"] != "strong" for x in m)


BLANK_AGE = [
    {"row_no": "1", "name": "श्रीनिभास वेमुला", "age": "", "sex": "पु", "place": "हैदराबाद, तेलंगाना", "box": [10, 100, 900, 140], "checked": True},
]


def test_child_searched_for_is_never_revealed_when_list_has_no_age(client):
    publish(client, BLANK_AGE)
    m = client.post("/api/search", json={"name": "Shrinivas Vemula", "age": "12", "sex": "M"}).json()["matches"]
    assert m, "the row should still be found"
    for x in m:
        assert x["minor"] is True and x["check_question"] is None
        r = client.post(f"/api/match/{x['match_id']}/check", json={"answer": "Hyderabad, Telangana"}).json()
        assert r["ok"] is False and r["minor"] is True and "reveal" not in r


def test_child_crop_refused_even_with_a_key(client):
    publish(client, BLANK_AGE)
    mid = client.post("/api/search", json={"name": "Shrinivas Vemula", "age": "12", "sex": "M"}).json()["matches"][0]["match_id"]
    db.execute("UPDATE matches SET reveal_key='k' WHERE id=?", (mid,))
    assert client.get(f"/api/match/{mid}/crop?k=k").status_code == 403


def test_adult_search_on_blank_age_row_still_asks_a_question(client):
    publish(client, BLANK_AGE)
    m = client.post("/api/search", json={"name": "Shrinivas Vemula", "age": "40", "sex": "M"}).json()["matches"][0]
    assert m["minor"] is False and m["check_question"]


def test_lock_survives_a_new_search(client):
    publish(client)
    q = {"name": "Meena Adhikari", "age": "28"}
    mid = client.post("/api/search", json=q).json()["matches"][0]["match_id"]
    for _ in range(3):
        client.post(f"/api/match/{mid}/check", json={"answer": "Biratnagar"})
    again = client.post("/api/search", json=q).json()["matches"][0]
    assert again["match_id"] != mid and again["locked"] is True
    r = client.post(f"/api/match/{again['match_id']}/check", json={"answer": "Pokhara 12"}).json()
    assert r["ok"] is False and r["locked"] is True


def test_scan_in_demo_mode_without_key_refuses_unknown_photo(client, monkeypatch):
    import io as _io
    monkeypatch.setenv("DEMO_MODE", "1")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    buf = _io.BytesIO()
    Image.new("RGB", (300, 200), "white").save(buf, "JPEG")
    r = client.post("/api/scan", headers=V, files={"photo": ("x.jpg", buf.getvalue(), "image/jpeg")},
                    data={"site": "Somewhere", "list_type": "injured"})
    assert r.status_code == 422 and "sample" in r.json()["detail"]
    assert client.get("/api/stats").status_code == 200


def test_demo_sample_published_twice_is_not_duplicated(client, monkeypatch):
    # The public demo is shared: a second visitor publishing the same sample list
    # must not add its rows again, and must be told about the existing alerts.
    monkeypatch.setattr(main, "DEMO_MODE", True)
    tok = client.post("/api/watch", json={"name": "Ram Thapa", "place": "Rasuwa"}).json()["token"]
    ext = {"rows": ROWS, "engine": "cache", "sample": "L99"}
    first = db.create_posting("Camp (demo)", "rescued", "2026-08-31", None, ext)
    second = db.create_posting("Camp (demo)", "rescued", "2026-08-31", None, ext)
    r1 = client.post(f"/api/postings/{first}/publish", json={"rows": ROWS}, headers=V).json()
    assert r1["alerts_created"] == 1 and "already" not in r1
    before = client.get("/api/stats").json()
    r2 = client.post(f"/api/postings/{second}/publish", json={"rows": ROWS}, headers=V).json()
    assert r2["already"] is True and r2["published"] == first
    assert r2["records"] == 3 and r2["alerts_created"] == 1
    assert client.get("/api/stats").json() == before
    assert len(client.get(f"/api/watch/{tok}").json()["alerts"]) == 1


def test_place_answer_needs_ward_when_list_has_one(client):
    publish(client)
    mid = client.post("/api/search", json={"name": "Meena Adhikari", "age": "28"}).json()["matches"][0]["match_id"]
    assert client.post(f"/api/match/{mid}/check", json={"answer": "Pokhara"}).json()["ok"] is False
    assert client.post(f"/api/match/{mid}/check", json={"answer": "Pokhara-12"}).json()["ok"] is True


def test_typed_district_alone_still_asks_question(client):
    publish(client)
    m = client.post("/api/search", json={"name": "Meena Adhikari", "age": "28", "place": "Pokhara"}).json()["matches"][0]
    assert m["check_question"] is not None


def test_single_name_part_refused(client):
    assert client.post("/api/search", json={"name": "Adhikari", "sex": "F"}).status_code == 400
    assert client.post("/api/watch", json={"name": "Tamang", "place": "Rasuwa"}).status_code == 400
