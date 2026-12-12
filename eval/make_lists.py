"""Generate synthetic posted lists (fictional people) as clean scans and as
phone-style wall photos, with a hidden answer key.

Usage: python make_lists.py OUT_DIR [seed] [hard]
Writes OUT_DIR/img/*.jpg and OUT_DIR/truth.json (each row also has "box" [x0,y0,x1,y1]
and "quad" (4 corner points) in pixels of the written image)
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = os.environ.get("FONT_DIR", "/tmp/fonts")
FONTS = {
    "deva_print": "NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf",
    "deva_hand": "Kalam-Regular.ttf",
    "tam_print": "NotoSansTamil%5Bwdth%2Cwght%5D.ttf",
    "tam_hand": "Kavivanar-Regular.ttf",
    "tel_print": "NotoSansTelugu%5Bwdth%2Cwght%5D.ttf",
    "tel_hand": "Gurajada-Regular.ttf",
    "latn_print": "NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf",  # has Latin glyphs
    "latn_hand": "Kalam-Regular.ttf",
}

DEVA_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")

POOLS = {
    "deva": {
        "given_m": ["राम", "हरि", "बिष्णु", "गोपाल", "सन्तोष", "कृष्ण", "दिल बहादुर", "पेम्बा", "लक्पा", "छिरिङ", "दावा", "पासाङ", "नारायण", "सुरेश", "तेन्जिङ"],
        "given_f": ["सीता", "कमला", "मीना", "सुनिता", "माया", "बिमला", "अनिता", "निमा", "डोल्मा", "सरिता", "लक्ष्मी", "पुष्पा", "यङ्जी", "गीता", "सुशिला"],
        "family": ["तामाङ", "गुरुङ", "श्रेष्ठ", "थापा", "लामा", "घले", "अधिकारी", "पौडेल", "राई", "मगर", "शेर्पा", "कार्की", "भट्टराई", "न्यौपाने", "खड्का"],
        "place": ["रसुवा, उत्तरगया-२", "रसुवा, गोसाइँकुण्ड-३", "रसुवा, कालिका-५", "रसुवा, आमाछोदिङमो-१", "नुवाकोट, बिदुर-४", "धादिङ, निलकण्ठ-६", "काठमाडौं-१०", "रसुवा, नौकुण्ड-२", "चितवन, भरतपुर-७", "कास्की, पोखरा-१२"],
        "sex": ("पु", "म"),
        "headers": ["क्र.सं.", "नाम थर", "उमेर", "लिङ्ग", "ठेगाना"],
        "titles": ["शिक्षण अस्पताल, महाराजगंज — घाइतेहरूको सूची", "जिल्ला प्रहरी कार्यालय रसुवा — उद्धार गरिएकाहरूको नामावली", "सैनिक ब्यारेक धुन्चे — अस्थायी शिविरमा रहेकाहरू", "पोखरा शवगृह — सनाखत हुन बाँकी"],
        "native_digits": True,
    },
    "tam": {
        "given_m": ["முருகன்", "ராஜேஷ்", "கார்த்திக்", "சுரேஷ்", "அன்பு", "செந்தில்", "பாலு", "குமார்", "வேலு", "மணி"],
        "given_f": ["கவிதா", "செல்வி", "லட்சுமி", "மீனா", "பிரியா", "தேவி", "ராணி", "வள்ளி", "சரண்யா", "அமுதா"],
        "family": ["ரா.", "க.", "மு.", "சு.", "பெ.", "வே.", "அ.", "சி."],
        "place": ["கடலூர்", "நாகப்பட்டினம்", "சென்னை, வேளச்சேரி", "தூத்துக்குடி", "காரைக்கால்", "சீர்காழி", "சிதம்பரம்", "மயிலாடுதுறை"],
        "sex": ("ஆ", "பெ"),
        "headers": ["எண்", "பெயர்", "வயது", "பாலினம்", "ஊர்"],
        "titles": ["அரசு மருத்துவமனை கடலூர் — சிகிச்சை பெறுவோர் பட்டியல்", "நிவாரண முகாம், பள்ளி வளாகம் — தங்கியிருப்போர்"],
        "native_digits": False,
        "initial_first": True,
    },
    "tel": {
        "given_m": ["వెంకటేశ్", "శ్రీనివాస్", "రవి", "నాగరాజు", "సురేశ్", "రాము", "కృష్ణ", "మహేశ్", "గోపాల్", "బాబు"],
        "given_f": ["లక్ష్మి", "పద్మ", "సునీత", "కళ్యాణి", "రాధ", "సరస్వతి", "అనిత", "దుర్గ", "శారద", "విజయ"],
        "family": ["రెడ్డి", "నాయుడు", "రావు", "శర్మ", "చౌదరి", "వర్మ", "గౌడ్"],
        "place": ["విజయవాడ", "గుంటూరు", "ఖమ్మం", "భద్రాచలం", "మచిలీపట్నం", "ఏలూరు", "రాజమండ్రి"],
        "sex": ("పు", "స్త్రీ"),
        "headers": ["సం.", "పేరు", "వయస్సు", "లింగం", "ఊరు"],
        "titles": ["ప్రభుత్వ ఆసుపత్రి విజయవాడ — చికిత్స పొందుతున్నవారు", "పునరావాస శిబిరం — నమోదైనవారి జాబితా"],
        "native_digits": False,
    },
    "latn": {
        "given_m": ["Ram", "Hari", "Pemba", "Lakpa", "Dawa", "Tenzing", "Krishna", "Santosh", "Gopal", "Narayan", "Wang Lei", "Chen Jun"],
        "given_f": ["Sita", "Kamala", "Nima", "Dolma", "Maya", "Bimala", "Yangji", "Sarita", "Li Na", "Zhang Min"],
        "family": ["Tamang", "Gurung", "Shrestha", "Thapa", "Lama", "Ghale", "Sherpa", "Rai", "Karki", "Poudel"],
        "place": ["Rasuwa, Uttargaya-2", "Rasuwa, Gosaikunda-3", "Nuwakot", "Kathmandu-10", "Kerung (Tibet)", "Dhunche", "Syabrubesi"],
        "sex": ("M", "F"),
        "headers": ["No.", "Name", "Age", "Sex", "Address"],
        "titles": ["Teaching Hospital Ward 4 — Admitted (injured)", "Red Cross desk Dhunche — Registered survivors"],
        "native_digits": False,
    },
}


def make_rows(script, n, rng):
    p = POOLS[script]
    rows = []
    for _ in range(n):
        female = rng.random() < 0.5
        given = rng.choice(p["given_f"] if female else p["given_m"])
        fam = rng.choice(p["family"])
        if script == "latn" and given in ("Wang Lei", "Chen Jun", "Li Na", "Zhang Min"):
            name = given
        elif p.get("initial_first"):
            name = f"{fam} {given}"
        else:
            name = f"{given} {fam}"
        age = rng.choice([rng.randint(2, 17), rng.randint(18, 85), rng.randint(18, 85)])
        rows.append({
            "name": name,
            "age": str(age),
            "sex": p["sex"][1] if female else p["sex"][0],
            "place": rng.choice(p["place"]),
        })
    return rows


def render(script, style, rows, title, rng):
    p = POOLS[script]
    font_path = os.path.join(FONT_DIR, FONTS[f"{script}_{style}"])
    hand = style == "hand"
    W, row_h = 1700, 92 if hand else 78
    H = 260 + row_h * (len(rows) + 1) + 80
    paper = (250, 248, 240) if not hand else (246, 244, 236)
    img = Image.new("RGB", (W, H), paper)
    d = ImageDraw.Draw(img)
    big = ImageFont.truetype(font_path, 50 if hand else 46, layout_engine=ImageFont.Layout.RAQM)
    ink = (20, 20, 25) if not hand else (25, 40, 120)
    d.text((60, 60), title, font=big, fill=ink)
    d.text((60, 140), "2026-08-29" if script != "deva" else "मिति: २०८३/०५/१३", font=ImageFont.truetype(font_path, 34, layout_engine=ImageFont.Layout.RAQM), fill=ink)
    cols = [60, 170, 820, 980, 1130]
    y0 = 220
    hdr = ImageFont.truetype(font_path, 38, layout_engine=ImageFont.Layout.RAQM)
    for x, h in zip(cols, p["headers"]):
        d.text((x, y0 + 14), h, font=hdr, fill=ink)
    if not hand:
        for i in range(len(rows) + 2):
            y = y0 + i * row_h
            d.line([(50, y), (W - 50, y)], fill=(90, 90, 90), width=2)
        for x in cols[1:] + [W - 50, 50]:
            d.line([(x - 12, y0), (x - 12, y0 + (len(rows) + 1) * row_h)], fill=(90, 90, 90), width=2)
    else:
        for i in range(len(rows) + 2):
            y = y0 + i * row_h + row_h - 8
            d.line([(40, y), (W - 40, y)], fill=(160, 180, 215), width=2)
    for i, r in enumerate(rows):
        y = y0 + (i + 1) * row_h
        num = str(i + 1)
        age = r["age"]
        if p["native_digits"]:
            num = num.translate(DEVA_DIGITS)
            age = age.translate(DEVA_DIGITS)
        cells = [num, r["name"], age, r["sex"], r["place"]]
        for x, val in zip(cols, cells):
            if hand:
                size = rng.randint(38, 46)
                f = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
                tw = int(d.textlength(val, font=f)) + 40
                layer = Image.new("RGBA", (tw, size * 2 + 20), (0, 0, 0, 0))
                ImageDraw.Draw(layer).text((10, 8), val, font=f, fill=ink + (255,))
                layer = layer.rotate(rng.uniform(-3.5, 3.5), resample=Image.BICUBIC, expand=True)
                img.paste(layer, (x + rng.randint(-6, 10), y + rng.randint(-6, 6)), layer)
            else:
                f = ImageFont.truetype(font_path, 38, layout_engine=ImageFont.Layout.RAQM)
                d.text((x, y + 14), val, font=f, fill=ink)
    # one box per data row, in pixels of this flat page: [x0, y0, x1, y1]
    boxes = [[40 if hand else 50, y0 + (i + 1) * row_h, W - (40 if hand else 50), y0 + (i + 2) * row_h]
             for i in range(len(rows))]
    return img, boxes


def find_coeffs(dst, src):
    m = []
    for (x, y), (X, Y) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -X * x, -X * y])
        m.append([0, 0, 0, x, y, 1, -Y * x, -Y * y])
    A = np.array(m, dtype=float)
    B = np.array(src, dtype=float).reshape(8)
    return np.linalg.solve(A, B).tolist()


def _project(c, pt):
    den = c[6] * pt[0] + c[7] * pt[1] + 1
    return (c[0] * pt[0] + c[1] * pt[1] + c[2]) / den, (c[3] * pt[0] + c[4] * pt[1] + c[5]) / den


def wall_photo(paper, rng, severity, boxes=None):
    """Paste paper on a wall, apply perspective, uneven light, blur, noise, JPEG."""
    pw, ph = paper.size
    margin = 260
    W, H = pw + 2 * margin, ph + 2 * margin
    wall = Image.new("RGB", (W, H), (rng.randint(150, 185), rng.randint(140, 170), rng.randint(120, 150)))
    noise = (np.random.default_rng(rng.randint(0, 10**6)).normal(0, 9, (H, W, 1))).repeat(3, 2)
    wall = Image.fromarray(np.clip(np.asarray(wall, dtype=float) + noise, 0, 255).astype("uint8"))
    ang = rng.uniform(-2, 2) * severity
    wall.paste(paper.rotate(ang, expand=False, fillcolor=(160, 150, 130)), (margin, margin))
    # perspective: shrink one side as if shot from an angle
    s = 0.10 + 0.16 * severity
    k = rng.choice([0, 1])
    dx, dy = W * s * rng.uniform(0.6, 1.0), H * s * rng.uniform(0.2, 0.6)
    src = [(0, 0), (W, 0), (W, H), (0, H)]
    if k == 0:  # left side further away
        dst = [(dx, dy), (W, 0), (W, H), (dx, H - dy)]
    else:
        dst = [(0, 0), (W - dx, dy), (W - dx, H - dy), (0, H)]
    coeffs = find_coeffs(dst, src)
    img = wall.transform((W, H), Image.PERSPECTIVE, coeffs, Image.BICUBIC, fillcolor=(60, 55, 50))
    # uneven lighting: a dark gradient from one corner plus a soft shadow band
    arr = np.asarray(img, dtype=float)
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy = rng.uniform(0, W), rng.uniform(0, H)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / math.hypot(W, H)
    light = 1.0 - (0.25 + 0.35 * severity) * dist
    band = 1 - 0.25 * severity * np.exp(-((xx - rng.uniform(0, W)) / (W * 0.08)) ** 2)
    arr = arr * light[..., None] * band[..., None]
    arr += np.random.default_rng(rng.randint(0, 10**6)).normal(0, 4 + 6 * severity, arr.shape)
    img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
    img = img.filter(ImageFilter.GaussianBlur(0.6 + 1.2 * severity))
    # phone-ish resolution
    target_w = int(1600 - 500 * severity)
    img = img.resize((target_w, int(H * target_w / W)), Image.LANCZOS)
    if boxes is None:
        return img
    # forward-map each row box (paper -> rotated -> pasted -> perspective -> resized)
    fwd = find_coeffs(src, dst)
    th = math.radians(ang)
    c, sn = math.cos(th), math.sin(th)
    sc = target_w / W

    def fmap(pt):
        dx, dy = pt[0] - pw / 2, pt[1] - ph / 2
        x, y = pw / 2 + dx * c + dy * sn + margin, ph / 2 - dx * sn + dy * c + margin
        x, y = _project(fwd, (x, y))
        return x * sc, y * sc

    out = []
    for (x0, y0, x1, y1) in boxes:
        pts = [fmap(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        out.append({"box": [max(0, round(min(xs))), max(0, round(min(ys))),
                            min(img.width, round(max(xs))), min(img.height, round(max(ys)))],
                    "quad": [[round(q[0]), round(q[1])] for q in pts]})
    return img, out


def main():
    out = sys.argv[1]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    rng = random.Random(seed)
    os.makedirs(os.path.join(out, "img"), exist_ok=True)
    plan = [
        # (script, style, condition, severity)
        ("deva", "print", "flat", 0.0),
        ("deva", "print", "wall", 0.5),
        ("deva", "print", "wall", 1.0),
        ("deva", "hand", "flat", 0.0),
        ("deva", "hand", "wall", 0.6),
        ("tam", "print", "wall", 0.5),
        ("tam", "hand", "wall", 0.6),
        ("tel", "print", "wall", 0.5),
        ("tel", "hand", "wall", 0.6),
        ("latn", "print", "wall", 0.5),
    ]
    if len(sys.argv) > 3 and sys.argv[3] == "hard":
        plan = [("deva", "print", "wall", 1.6), ("deva", "hand", "wall", 1.6),
                ("tam", "hand", "wall", 1.6), ("tel", "hand", "wall", 1.6)]
    truth = []
    for i, (script, style, cond, sev) in enumerate(plan):
        rows = make_rows(script, 12, rng)
        title = rng.choice(POOLS[script]["titles"])
        paper, flat_boxes = render(script, style, rows, title, rng)
        if cond == "flat":
            img = paper
            boxes = [{"box": b, "quad": [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]]} for b in flat_boxes]
        else:
            img, boxes = wall_photo(paper, rng, sev, flat_boxes)
        for r, b in zip(rows, boxes):
            r["box"], r["quad"] = b["box"], b["quad"]
        name = f"list{i:02d}.jpg"
        img.save(os.path.join(out, "img", name), quality=72 if cond == "wall" else 90)
        truth.append({"file": name, "script": script, "style": style, "condition": cond, "severity": sev, "title": title, "rows": rows})
    with open(os.path.join(out, "truth.json"), "w", encoding="utf-8") as f:
        json.dump(truth, f, ensure_ascii=False, indent=1)
    print("wrote", len(truth), "images")


if __name__ == "__main__":
    main()
