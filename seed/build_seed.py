"""Render the demo posted-list images from seed/src/records.csv and write
row boxes, so that seed/postings.json can carry a pre-read scan of each list.

Every image carries a footer that says it is a fictional sample.
Run: python seed/build_seed.py FONT_DIR   (from the repo root)
Writes seed/img/*, seed/boxes.json (boxes + shown cells per image).
"""
import csv
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
DATA, FONTS, OUT = HERE / "src", Path(sys.argv[1]), HERE / "img"
CUR = None
BOXES, CELLS, TITLES = {}, {}, {}
XFORM = {}
OUT.mkdir(parents=True, exist_ok=True)
rng = random.Random(7)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size, layout_engine=ImageFont.Layout.RAQM)


DEV, DEV_SERIF = "NotoSansDevanagari.ttf", "NotoSerifDevanagari.ttf"
LAT, MONO = "NotoSans.ttf", "NotoSansMono.ttf"
TAM, TEL = "NotoSansTamil.ttf", "NotoSansTelugu.ttf"
HAND_DEV, HAND_TEL, HAND_TAM = "Kalam-Regular.ttf", "Mallanna-Regular.ttf", "Kavivanar-Regular.ttf"

records = list(csv.DictReader(open(DATA / "records.csv", encoding="utf-8")))
lists = {l["list_id"]: l for l in csv.DictReader(open(DATA / "lists.csv", encoding="utf-8"))}
by_list = {}
for r in records:
    by_list.setdefault(r["list_id"], []).append(r)

FOOT = {
    "dev": "काल्पनिक नमूना — सबै नाम काल्पनिक हुन् | SYNTHETIC DEMO — all names fictional",
    "lat": "SYNTHETIC DEMO — all names fictional",
    "ta": "மாதிரி — அனைத்து பெயர்களும் கற்பனை | SYNTHETIC DEMO — all names fictional",
    "te": "నమూనా — అన్ని పేర్లు కల్పితం | SYNTHETIC DEMO — all names fictional",
}
FOOT_FONT = {"dev": DEV, "lat": LAT, "ta": TAM, "te": TEL}


def footer(img, script, y=None, color=(120, 120, 120)):
    d = ImageDraw.Draw(img)
    f = font(FOOT_FONT[script], 22)
    y = y or img.height - 50
    d.text((60, y), FOOT[script], font=f, fill=color)
    if script != "lat":
        pass


def table(d, x0, y0, cols, rows, fnt, hfnt, row_h=58, line=(60, 60, 60), pad=12):
    """cols: list of (header, width). rows: list of list of str."""
    total_w = sum(w for _, w in cols)
    y = y0
    d.rectangle([x0, y, x0 + total_w, y + row_h], fill=(230, 230, 230))
    x = x0
    for h, w in cols:
        d.text((x + pad, y + row_h / 2), h, font=hfnt, fill=(0, 0, 0), anchor="lm")
        x += w
    y += row_h
    BOXES[CUR] = [[x0, y + i * row_h, x0 + total_w, y + (i + 1) * row_h] for i in range(len(rows))]
    CELLS[CUR] = [list(r) for r in rows]
    for row in rows:
        x = x0
        for (h, w), val in zip(cols, row):
            d.text((x + pad, y + row_h / 2), val, font=fnt, fill=(15, 15, 15), anchor="lm")
            x += w
        y += row_h
    # grid
    for i in range(len(rows) + 2):
        d.line([x0, y0 + i * row_h, x0 + total_w, y0 + i * row_h], fill=line, width=2)
    x = x0
    for _, w in cols + [("", 0)]:
        d.line([x, y0, x, y0 + (len(rows) + 1) * row_h], fill=line, width=2)
        x += w
    return y


def dev_num(n):
    return str(n).translate(str.maketrans("0123456789", "०१२३४५६७८९"))


def paper(w, h, tone=(250, 249, 244), noise=6):
    img = Image.new("RGB", (w, h), tone)
    px = img.load()
    for _ in range(w * h // 30):
        x, y = rng.randrange(w), rng.randrange(h)
        v = rng.randint(-noise, noise)
        c = px[x, y]
        px[x, y] = tuple(max(0, min(255, ch + v)) for ch in c)
    return img


# ---------------- L01: printed Devanagari hospital list ----------------
def printed_dev(lid, title_lines, cols, rowfn, fname, size=(1500, 1500)):
    global CUR
    CUR = lid
    TITLES[lid] = title_lines[0][0]
    rows = by_list[lid]
    h = 360 + 58 * (len(rows) + 1) + 140
    img = paper(size[0], h)
    d = ImageDraw.Draw(img)
    y = 50
    for i, (t, sz) in enumerate(title_lines):
        f = font(DEV_SERIF if i == 0 else DEV, sz)
        d.text((size[0] / 2, y), t, font=f, fill=(0, 0, 0), anchor="ma")
        y += sz + 22
    y += 20
    table(d, 60, y, cols, [rowfn(r) for r in rows], font(DEV, 30), font(DEV, 28))
    footer(img, "dev")
    img.save(OUT / fname)
    return img


def l01():
    l = lists["L01"]
    return printed_dev(
        "L01",
        [("जिल्ला अस्पताल (नमूना) — घाइते बिरामीहरूको सूची", 44),
         ("बाढी पहिरो प्रभावित · भर्ना मिति: २०२६-०८-२८", 30),
         ("आफन्तहरूले सोधपुछ कक्षमा सम्पर्क गर्नुहोला", 28)],
         [("क्र.सं.", 110), ("नाम थर", 470), ("उमेर", 130), ("लिङ्ग", 140), ("ठेगाना", 380), ("वार्ड", 150)],
        lambda r: [dev_num(r["row"]), r["name_as_written"], r["age_as_written"], r["sex_as_written"],
                   r["address_as_written"], rng.choice(["सर्जिकल", "अर्थो", "आइसीयू", "मेडिकल"])],
        l["image"])


def l02():
    l = lists["L02"]
    places = ["त्रिशूली किनार", "बेत्रावती", "धुन्चे सडक", "स्याफ्रुबेसी", "टिमुरे", "देवघाट"]
    return printed_dev(
        "L02",
        [("सनाखत हुन बाँकी शवहरूको विवरण (नमूना)", 44),
         ("शवको फोटो सूचना पाटीमा राखिएको छ · मिति: २०२६-०८-२९", 30),
         ("पहिचान भएमा प्रहरी डेस्कमा सम्पर्क गर्नुहोस्", 28)],
        [("शव नं.", 130), ("लिङ्ग", 130), ("अनुमानित उमेर", 230), ("लुगा / सामान", 560), ("भेटिएको स्थान", 330)],
        lambda r: ["U-" + dev_num(100 + int(r["row"])), r["sex_as_written"], dev_num(r["age_as_written"]),
                   r["note_as_written"], rng.choice(places)],
        l["image"])


def _age(r):
    a = r["age_as_written"].translate(str.maketrans("०१२३४५६७८९", "0123456789")).strip("~")
    return int(a) if a.isdigit() else 99


def reporter(r, rel):
    """Who reported the person missing. The demo hero (P001) was reported by his daughter."""
    who = rng.choice(["आमा", "बुबा"]) if _age(r) < 18 else rng.choice(rel)
    return "छोरी" if r["person_id"] == "P001" else who


def l08():
    global CUR
    CUR = "L08"
    TITLES[CUR] = "गाउँपालिका (नमूना), वडा नं. ५ को कार्यालय — सूचना"
    rows = by_list["L08"]
    W = 1500
    h = 640 + 58 * (len(rows) + 1) + 200
    img = paper(W, h)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 50), "गाउँपालिका (नमूना), वडा नं. ५ को कार्यालय", font=font(DEV_SERIF, 40), fill=0, anchor="ma")
    d.text((W / 2, 110), "रसुवा", font=font(DEV, 32), fill=0, anchor="ma")
    d.text((W / 2, 180), "सूचना", font=font(DEV_SERIF, 54), fill=(150, 0, 0), anchor="ma")
    body = ["भोटेकोशी बाढीमा बेपत्ता भई यस वडामा दर्ता भएका व्यक्तिहरूको विवरण तल प्रकाशित",
            "गरिएको छ। यो सूची मृत घोषणाको प्रयोजनका लागि जिल्ला समितिमा पठाइनेछ।",
            "कसैको दाबी, उजुरी वा विरोध भए सूचना प्रकाशित भएको मितिले ३ (तीन) दिनभित्र",
            "आवश्यक प्रमाणसहित वडा कार्यालयमा पेश गर्नुहोला।   मिति: २०२६-१०-२०"]
    y = 270
    for line in body:
        d.text((80, y), line, font=font(DEV, 30), fill=0)
        y += 52
    y += 30
    cols = [("क्र.सं.", 110), ("बेपत्ता व्यक्तिको नाम", 470), ("उमेर", 130), ("लिङ्ग", 140),
            ("स्थायी ठेगाना", 300), ("निवेदक नाता", 230)]
    rel = ["छोरा", "छोरी", "श्रीमती", "श्रीमान्", "दाजु", "आमा", "बुबा", "वडाध्यक्ष"]
    table(d, 60, y, cols, [[dev_num(r["row"]), r["name_as_written"], r["age_as_written"], r["sex_as_written"],
                            r["address_as_written"], reporter(r, rel)] for r in rows], font(DEV, 30), font(DEV, 28))
    d.text((W - 380, h - 120), "वडा सचिव (नमूना)", font=font(DEV, 28), fill=0)
    footer(img, "dev")
    img.save(OUT / lists["L08"]["image"])


# ---------------- L03: typed English register ----------------
def l03():
    global CUR
    CUR = "L03"
    TITLES[CUR] = "RESCUE CAMP REGISTER (DEMO) - PERSONS RESCUED / SHELTERED"
    rows = by_list["L03"]
    W = 1500
    h = 330 + 52 * len(rows) + 160
    img = paper(W, h, tone=(246, 243, 232), noise=10)
    d = ImageDraw.Draw(img)
    mono = font(MONO, 30)
    for i, t in enumerate(["RESCUE CAMP REGISTER (DEMO) - PERSONS RESCUED / SHELTERED",
                           "CAMP: DHUNCHE AREA        DATE: 29-AUG-2026        SHEET 3 OF 7",
                           "-" * 70]):
        d.text((60, 50 + i * 48), t, font=mono, fill=(30, 30, 30))
    hdr = f"{'SN':<4}{'NAME':<30}{'AGE':<6}{'SEX':<8}{'ADDRESS':<28}"
    d.text((60, 210), hdr, font=mono, fill=(20, 20, 20))
    y = 262
    BOXES[CUR], CELLS[CUR] = [], []
    for r in rows:
        BOXES[CUR].append([50, y - 6, 60 + mono.getlength("M") * 76, y + 46])
        CELLS[CUR].append([r["row"], r["name_as_written"].upper()[:29], r["age_as_written"], r["sex_as_written"][:1],
                           r["address_as_written"].upper()[:28]])
        line = f"{r['row']:<4}{r['name_as_written'].upper()[:29]:<30}{r['age_as_written']:<6}{r['sex_as_written'][:1]:<8}{r['address_as_written'].upper()[:28]:<28}"
        x = 60
        for ch in line:
            ink = rng.randint(10, 90)
            d.text((x + rng.uniform(-0.8, 0.8), y + rng.uniform(-1.2, 1.2)), ch, font=mono, fill=(ink, ink, ink + 10))
            x += mono.getlength("M")
        y += 52
    d.text((60, y + 20), "CHECKED BY: ____________   (fictional sample)", font=mono, fill=(40, 40, 40))
    footer(img, "lat")
    XFORM[CUR] = rot_map(img.size, -0.6, True)
    img = img.rotate(-0.6, resample=Image.BICUBIC, expand=True, fillcolor=(246, 243, 232))
    img.save(OUT / lists["L03"]["image"])


# ---------------- L06: printed Tamil list ----------------
def l06():
    global CUR
    CUR = "L06"
    TITLES[CUR] = "மாநில உதவி மையம் (மாதிரி) — நேபாள வெள்ளம்"
    rows = by_list["L06"]
    W = 1500
    h = 360 + 58 * (len(rows) + 1) + 140
    img = paper(W, h)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 50), "மாநில உதவி மையம் (மாதிரி) — நேபாள வெள்ளம்", font=font(TAM, 42), fill=0, anchor="ma")
    d.text((W / 2, 120), "குடும்பத்தினர் தெரிவித்த காணாமல் போனவர்கள் பட்டியல் · 01-09-2026", font=font(TAM, 28), fill=0, anchor="ma")
    d.text((W / 2, 170), "தகவல் தெரிந்தால் உதவி மையத்தை தொடர்பு கொள்ளவும்", font=font(TAM, 26), fill=0, anchor="ma")
    cols = [("எண்", 90), ("பெயர்", 400), ("வயது", 120), ("பாலினம்", 160), ("ஊர்", 320), ("குழு", 280)]
    grp = ["யாத்திரை குழு A", "யாத்திரை குழு B", "தனிப்பயணம்", "சுற்றுலா குழு"]
    table(d, 60, 240, cols, [[r["row"], r["name_as_written"], r["age_as_written"], r["sex_as_written"],
                               r["address_as_written"], rng.choice(grp)] for r in rows], font(TAM, 28), font(TAM, 26))
    footer(img, "ta")
    img.save(OUT / lists["L06"]["image"])


# ---------------- Handwriting ----------------
def hand_word(text, fnt, ink, angle):
    w = int(fnt.getlength(text)) + 30
    h = int(fnt.size * 2.0)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((10, h / 2), text, font=fnt, fill=ink + (235,), anchor="lm")
    return layer.rotate(angle, resample=Image.BICUBIC, expand=True)


def handwritten(lid, title, subtitle, cols, rowfn, hand_font, label_font, script, fname, ink=(25, 40, 120)):
    global CUR
    CUR = lid
    TITLES[lid] = title
    rows = by_list[lid]
    W, row_h = 1500, 78
    h = 300 + row_h * (len(rows) + 1) + 160
    img = paper(W, h, tone=(252, 250, 238), noise=8)
    d = ImageDraw.Draw(img)
    # ruled notebook lines + margin
    for y in range(240, h - 100, row_h):
        d.line([0, y, W, y], fill=(170, 190, 220), width=2)
    d.line([110, 0, 110, h], fill=(220, 120, 120), width=2)
    tf = font(hand_font, 52)
    img.alpha_composite if False else None
    base = img.convert("RGBA")
    base.alpha_composite(hand_word(title, tf, ink, rng.uniform(-1.5, 1.5)), (140, 50))
    base.alpha_composite(hand_word(subtitle, font(hand_font, 38), ink, rng.uniform(-1.5, 1.5)), (160, 140))
    hf = font(hand_font, 40)
    y = 240 + 12
    x = 130
    for hname, w in cols:
        base.alpha_composite(hand_word(hname, hf, ink, rng.uniform(-2, 2)), (x, y))
        x += w
    y += row_h
    BOXES[lid], CELLS[lid] = [], []
    for r in rows:
        x = 130
        BOXES[lid].append([112, y + 3, 130 + sum(w for _, w in cols), y + 81])
        CELLS[lid].append(list(rowfn(r)))
        for (hname, w), val in zip(cols, rowfn(r)):
            if val:
                size = rng.randint(38, 46)
                wd = hand_word(val, font(hand_font, size), tuple(max(0, c + rng.randint(-15, 15)) for c in ink),
                               rng.uniform(-3, 3))
                base.alpha_composite(wd, (int(x + rng.uniform(-6, 10)), int(y + rng.uniform(-10, 6))))
            x += w
        # occasional strike-through correction
        if rng.random() < 0.12:
            ImageDraw.Draw(base).line([x - 200, y + 40, x - 60, y + 34], fill=ink + (255,), width=3)
        y += row_h
    img = base.convert("RGB")
    footer(img, script)
    return img


def photo_finish(img, angle_deg=0.0, warp=0.0, shadow=True, blur=0.8, wall=(120, 115, 105), tape=True, out=None):
    """Make a flat page look like a phone photo of a page taped to a wall."""
    pw, ph = img.size
    margin = int(0.12 * pw)
    canvas = Image.new("RGB", (pw + 2 * margin, ph + 2 * margin), wall)
    cp = canvas.load()
    for _ in range(canvas.width * canvas.height // 12):  # rough wall texture
        x, y = rng.randrange(canvas.width), rng.randrange(canvas.height)
        v = rng.randint(-22, 22)
        cp[x, y] = tuple(max(0, min(255, c + v)) for c in wall)
    canvas = canvas.filter(ImageFilter.GaussianBlur(1.2))
    if shadow:
        sh = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(sh).rectangle([margin + 14, margin + 18, margin + pw + 14, margin + ph + 18], fill=120)
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        canvas = Image.composite(Image.new("RGB", canvas.size, (40, 40, 40)), canvas, sh)
    canvas.paste(img, (margin, margin))
    if tape:
        d = ImageDraw.Draw(canvas, "RGBA")
        for (tx, ty) in [(margin + 40, margin - 20), (margin + pw - 200, margin - 20)]:
            d.rectangle([tx, ty, tx + 160, ty + 55], fill=(235, 225, 180, 170))
    # perspective: shrink the top edge and skew
    W, H = canvas.size
    k = warp
    src = [(0, 0), (W, 0), (W, H), (0, H)]
    dst = [(W * k, H * k * 0.4), (W * (1 - k * 0.3), 0), (W, H), (W * k * 0.2, H * (1 - k * 0.1))]
    coeffs = _perspective_coeffs(dst, src)
    canvas = canvas.transform((W, H), Image.PERSPECTIVE, coeffs, Image.BICUBIC, fillcolor=wall)
    fwd = _perspective_coeffs(src, dst)
    canvas = canvas.rotate(angle_deg, resample=Image.BICUBIC, expand=False, fillcolor=wall)
    rm = rot_map((W, H), angle_deg, False)

    def _xf(pt):
        x, y = pt[0] + margin, pt[1] + margin
        den = fwd[6] * x + fwd[7] * y + 1
        x, y = (fwd[0] * x + fwd[1] * y + fwd[2]) / den, (fwd[3] * x + fwd[4] * y + fwd[5]) / den
        x, y = rm((x, y))
        return x * 0.75, y * 0.75
    XFORM[CUR] = _xf
    # uneven light
    grad = Image.linear_gradient("L").resize(canvas.size)
    shade = grad.point(lambda v: 255 - v // 5)  # darker towards the bottom, smooth
    canvas = Image.composite(canvas, Image.new("RGB", canvas.size, 0), shade)
    canvas = canvas.filter(ImageFilter.GaussianBlur(blur))
    canvas = canvas.resize((int(W * 0.75), int(H * 0.75)), Image.LANCZOS)
    return canvas


def rot_map(size, angle_deg, expand):
    """Forward map of PIL Image.rotate (counter-clockwise, about the centre)."""
    w, h = size
    th = math.radians(angle_deg)
    c, s_ = math.cos(th), math.sin(th)
    if expand:
        nw = abs(w * c) + abs(h * s_)
        nh = abs(w * s_) + abs(h * c)
        nw, nh = math.ceil(nw), math.ceil(nh)
    else:
        nw, nh = w, h

    def f(pt):
        dx, dy = pt[0] - w / 2, pt[1] - h / 2
        return nw / 2 + dx * c + dy * s_, nh / 2 - dx * s_ + dy * c
    return f


def _perspective_coeffs(pa, pb):
    import numpy as np
    m = []
    for p1, p2 in zip(pa, pb):
        m.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]])
        m.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    A = np.array(m, dtype=float)
    B = np.array(pb, dtype=float).reshape(8)
    return np.linalg.solve(A, B).tolist()


def l04():
    rows = by_list["L04"]
    page = printed_dev(
        "L04",
        [("शिक्षण अस्पताल (नमूना) — भर्ना भएका बाढी पीडित", 44),
         ("अद्यावधिक: २०२६-०८-३० बेलुका ६ बजे", 30),
         ("नाम नभेटिए सोधपुछ कक्ष नं. २ मा जानुहोस्", 28)],
        [("क्र.सं.", 110), ("नाम थर", 470), ("उमेर", 130), ("लिङ्ग", 140), ("ठेगाना", 380), ("वार्ड", 150)],
        lambda r: [dev_num(r["row"]), r["name_as_written"], r["age_as_written"], r["sex_as_written"],
                   r["address_as_written"], rng.choice(["इमर्जेन्सी", "सर्जिकल", "अर्थो"])],
        "_L04_flat.png")
    photo = photo_finish(page, angle_deg=3.0, warp=0.06, blur=1.0)
    photo.save(OUT / lists["L04"]["image"], quality=78)
    (OUT / "_L04_flat.png").unlink()


def l05():
    img = handwritten(
        "L05", "राहत शिविर — आज आइपुगेकाहरू", "मिति २०२६-०८-३१ (नमूना)",
        [("क्र.", 100), ("नाम", 470), ("उमेर", 150), ("लि.", 120), ("कहाँबाट", 480)],
        lambda r: [dev_num(r["row"]), r["name_as_written"], r["age_as_written"], r["sex_as_written"],
                   r["address_as_written"]],
        HAND_DEV, DEV, "dev", None)
    photo = photo_finish(img, angle_deg=-2.0, warp=0.05, blur=0.9, wall=(150, 140, 120))
    photo.save(OUT / lists["L05"]["image"], quality=80)


def l07():
    img = handwritten(
        "L07", "తెలుగు సంఘం (నమూనా) — కనిపించని వారి జాబితా", "కుటుంబాలు ఇచ్చిన వివరాలు, 02-09-2026",
        [("సం.", 100), ("పేరు", 520), ("వయస్సు", 170), ("లింగం", 150), ("ఊరు", 400)],
        lambda r: [r["row"], r["name_as_written"], r["age_as_written"], r["sex_as_written"], r["address_as_written"]],
        HAND_TEL, TEL, "te", None, ink=(20, 20, 20))
    photo = photo_finish(img, angle_deg=1.5, warp=0.03, blur=0.7, wall=(200, 200, 195), tape=False, shadow=True)
    photo.save(OUT / lists["L07"]["image"], quality=82)


if __name__ == "__main__":
    for fn in (l01, l02, l03, l04, l05, l06, l07, l08):
        fn()
    boxes = {}
    for lid, l in lists.items():
        if not l["image"]:
            continue
        im = Image.open(OUT / l["image"])
        f = XFORM.get(lid, lambda p: p)
        out, quads = [], []
        for (x0, y0, x1, y1) in BOXES[lid]:
            pts = [f(p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            out.append([max(0, round(min(xs))), max(0, round(min(ys))),
                        min(im.width, round(max(xs))), min(im.height, round(max(ys)))])
            quads.append([[round(px), round(py)] for px, py in pts])
        boxes[l["image"]] = {"w": im.width, "h": im.height, "title": TITLES[lid], "cells": CELLS[lid], "boxes": out, "quads": quads}
    (HERE / "boxes.json").write_text(json.dumps(boxes, indent=1, ensure_ascii=False), encoding="utf-8")
    # ground truth per image (what a perfect scan should return)
    gt = {}
    for lid, l in lists.items():
        if not l["image"]:
            continue
        gt[l["image"]] = {"list_id": lid, "site": l["site"], "district": l["district"], "date": l["date"],
                          "list_type": l["list_type"], "script": l["script"], "style": l["style"],
                          "rows": [{k: r[k] for k in ("row", "record_id", "name_as_written", "age_as_written",
                                                      "sex_as_written", "address_as_written", "note_as_written")}
                                   for r in by_list[lid]]}
    (OUT / "ground_truth.json").write_text(json.dumps(gt, indent=1, ensure_ascii=False), encoding="utf-8")
    print("done", sorted(p.name for p in OUT.iterdir()))
