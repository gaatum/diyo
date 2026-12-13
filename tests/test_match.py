from app import gate
from app.match import THRESHOLD, score


def alerts(search, record):
    return score(search, record)[0] >= THRESHOLD


HERO = {"name": "செல்வம்", "age": "62", "sex": "M"}


def test_hero_finds_father_across_scripts():
    rec = {"name": "के. सेल्भम", "age": "६३", "sex": "पु", "place": "तिरुची, तमिलनाडु"}
    assert alerts(HERO, rec)


def test_young_namesake_from_salem_is_held_back():
    for rec in ({"name": "R. SELVEM", "age": "31", "sex": "M", "place": "SALEM, TN"},
                {"name": "ர. செல்வம்", "age": "31", "sex": "ஆண்", "place": "சேலம்"}):
        conf, parts = score(HERO, rec)
        assert conf < THRESHOLD
        assert any("15 years" in n for n in parts[0]["notes"])


def test_shared_family_name_alone_is_not_an_alert():
    search = {"name": "Pasang Tamang", "place": "Rasuwa", "sex": "M"}
    assert not alerts(search, {"name": "दिपक तामाङ", "age": "", "sex": "पु.", "place": "रसुवा-५"})
    assert alerts(search, {"name": "पासाङ तामाङ", "age": "", "sex": "पु.", "place": "रसुवा-५"})


def test_two_people_with_the_same_name_are_told_apart_by_age():
    search = {"name": "Pasang Tamang", "age": "19", "sex": "M"}
    young = score(search, {"name": "PASANG TAMANG", "age": "19", "sex": "M", "place": "RASUVA-2"})[0]
    older = score(search, {"name": "पासाङ्ग तामाङ्ग", "age": "४८", "sex": "पु", "place": "रसुवा-१"})[0]
    assert young >= THRESHOLD > older


def test_spelling_variants_still_alert():
    pairs = [
        ({"name": "Sunil Singh", "age": "28", "place": "Patna"}, {"name": "सुनील सिंह", "age": "28", "place": "Patna"}),
        ({"name": "Hari Poudel", "age": "15", "place": "Nuwakot"}, {"name": "हरि पौड्याल", "age": "~१५", "place": "नुवाकोट-८"}),
        ({"name": "Dil Kumar Pariyar", "age": "17", "place": "Rasuwa"}, {"name": "दिलकुमार परियार", "age": "१७", "place": "रसुवा-९"}),
        ({"name": "Pothula Ramesh Rao", "age": "70", "sex": "M"}, {"name": "पोथुला रमेस राव", "age": "६९", "sex": "पु", "place": "तेलंगाना, भारत"}),
    ]
    for search, rec in pairs:
        assert alerts(search, rec), search["name"]


def test_name_and_sex_only_still_alerts_when_nothing_else_can_be_compared():
    assert alerts({"name": "Nima Ghale", "sex": "F"}, {"name": "निमा घले", "age": "१२", "sex": "म", "place": "रसुवा"})


def test_age_and_place_both_loosely_off_is_held_back():
    search = {"name": "Dolma Lama", "age": "61", "sex": "F", "place": "Nuwakot"}
    assert not alerts(search, {"name": "डोल्मा लामा", "age": "~५०", "sex": "महिला", "place": "सिन्धुपाल्चोक-६"})


def test_check_question_accepts_short_town_name():
    row = {"r_place": "तिरुची, तमिलनाडु"}
    assert gate.answer_ok("place", "Trichy", row)
    assert not gate.answer_ok("place", "Salem", row)
