# make_images.py - fertige Bilder der Gruppe D auf Hollowmere Manor (Halloween, Auftrag HD 11.12.2026):
# Baustein "chute" (Clear the Prop Chute) und "bake" (Bake Spooky Cookies).
#
#   python make_images.py          alle fertigen Bilder neu erzeugen, Kontaktblatt und Vorschauen bauen
#
# Rohbilder (gen_raw.sh, Prompts in prompts/): _rework/winter/roh/HD/hd_chute_sheet.png, hd_bake_sheet.png (je 3 x 2 Motive),
# hd_scene_fireplace.png. Fehlt ein Rohbild, zeichnet das Skript das Teil mit Pillow (Ersatz, damit der Baustein nie eine
# graue Flaeche zeigt). Zwischenstufe: _rework/winter/roh/HD/cut/. Ziel: UnknownsHalloween/Resources/villa/task_hm_<art>_<teil>.png.
# Masse wie die Winterteile (UnknownsColdCase/Resources/wmanor/task_wm_chute_*.png, task_villa_bake_*.png), 100 px je Einheit:
#   chute: piece0..2 lange Stuecke waagerecht, 270 px lang (der Baustein bringt sie selbst auf 2,45 Einheiten)
#          hatch 380 x 330 (Mitte), item0/1 Sortiergut (Groesse setzt der Baustein), bin0/1 160 x 140 (auf der Unterkante),
#          scene0 644 x 400 (Kaminzimmer); scene1 ist die Wintergarten-Szene der Gruppe C (Zuordnung in HollowmereTasksD.cs)
#   bake:  board 330 x 260, tray 250 x 230, cutter 96 x 96, raw/done und raw_1..3/done_1..3 (laengste Seite 94 px)

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
TOR = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TOR, "_rework", "winter", "tools"))
import schnitt as S  # noqa: E402

RAW = os.path.join(TOR, "_rework", "winter", "roh", "HD")
CUT = os.path.join(RAW, "cut")
OUT = os.path.join(TOR, "UnknownsHalloween", "Resources", "villa")
SS = 4
INK = (34, 22, 18, 255)
COOKIE = 94                                                     # laengste Seite eines Kekses
DOUGH = np.array((236, 198, 142), np.float32)                   # Kuerbisgewuerz-Teig, etwas waermer als der Winterteig


def target(kind, part):
    return os.path.join(OUT, f"task_hm_{kind}_{part}.png")


def cut(name):
    return os.path.join(CUT, name + ".png")


def raw_path(name):
    return os.path.join(RAW, name + ".png")


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def finish(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def sc(*v):
    return [x * SS for x in v]


def disk(r):
    r = max(1, int(round(r)))
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def save(im, dst):
    im.save(dst, optimize=True)
    print(f"{os.path.basename(dst)} {im.width}x{im.height}")
    return dst


def length(im, px):
    """Waagerechtes Stueck auf px Breite bringen (Seitenverhaeltnis bleibt)."""
    im = S.trim(im.convert("RGBA"))
    k = px / im.width
    return im.resize((px, max(1, round(im.height * k))), Image.LANCZOS)


def fit(im, w, h, anchor):
    im = S.trim(im.convert("RGBA"))
    k = min(w / im.width, h / im.height)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = h - im.height if anchor == "unten" else (h - im.height) // 2
    out.alpha_composite(im, ((w - im.width) // 2, y))
    return out


def framed(im, r=16):
    """Mauerstueck aus dem Blatt: Ecken runden und dunkle Kontur setzen (wie task_hm_sack_chute der Gruppe A)."""
    x0, y0, x1, y1 = im.getchannel("A").getbbox()
    w, h = x1 - x0, y1 - y0
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), r * SS, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    part = im.crop((x0, y0, x1, y1))
    part.putalpha(Image.fromarray(np.minimum(np.asarray(part.getchannel("A")), np.asarray(m)), "L"))
    line = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(line).rounded_rectangle((2, 2, w * SS - 3, h * SS - 3), r * SS, outline=INK, width=5 * SS)
    part.alpha_composite(line.resize((w, h), Image.LANCZOS))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(part, (x0, y0))
    return out


def sheet_parts(raw, names):
    """Ein 3 x 2-Blatt zerlegen; liefert {name: Bild} nur fuer die Zellen, die da sind."""
    src = raw_path(raw)
    if not os.path.exists(src):
        print(f"FEHLT (Pillow-Ersatz): {raw}")
        return {}
    os.makedirs(CUT, exist_ok=True)
    S.blatt(src, 3, 2, CUT, names)
    return {n: Image.open(cut(n)).convert("RGBA") for n in names if n != "-" and os.path.exists(cut(n))}


def desaturate_edges(im):
    """Saum vom Freistellen: halbtransparente Randpixel mit Magentastich entfaerben und abdunkeln."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    al = a[..., 3]
    edge = (al > 0) & (al < 250)
    pink = (a[..., 0] > a[..., 1] + 40) & (a[..., 2] > a[..., 1] + 40)
    m = edge | pink & (al > 0)
    g = a[..., :3].mean(axis=2) * 0.45
    for c in range(3):
        a[..., c][m] = g[m]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------ Pillow-Ersatz der Chute-Teile

def p_broom():
    w, h = 270, 90
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(sc(4, 36, 196, 56), radius=10 * SS, fill=INK)
    d.rounded_rectangle(sc(8, 40, 192, 52), radius=6 * SS, fill=(118, 76, 42))
    d.rectangle(sc(12, 47, 188, 52), fill=(92, 58, 32))
    fan = [(190, 38), (266, 10), (266, 80), (190, 52)]
    d.polygon([(x * SS, y * SS) for x, y in fan], fill=INK)
    inner = [(196, 41), (261, 16), (261, 74), (196, 49)]
    d.polygon([(x * SS, y * SS) for x, y in inner], fill=(224, 190, 108))
    d.polygon([(x * SS, y * SS) for x, y in [(196, 46), (261, 50), (261, 74), (196, 49)]], fill=(190, 152, 78))
    for k in range(7):
        y1 = 20 + k * 9
        d.line(sc(204, 45 + (k - 3) * 1.2, 258, y1), fill=(150, 112, 52), width=int(1.5 * SS))
    d.rounded_rectangle(sc(184, 36, 202, 56), radius=4 * SS, fill=INK)
    d.rounded_rectangle(sc(187, 39, 199, 53), radius=3 * SS, fill=(172, 130, 70))
    d.line(sc(188, 46, 198, 46), fill=(120, 88, 44), width=2 * SS)
    return finish(im)


def p_bone(w=270, h=85):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    r, cy = 21, h / 2
    knobs = [(30, cy - 15), (30, cy + 15), (w - 30, cy - 15), (w - 30, cy + 15)]
    for grow, col in ((4, INK), (0, (240, 230, 204))):
        d.rounded_rectangle(sc(30, cy - 13 - grow, w - 30, cy + 13 + grow), radius=8 * SS, fill=col)
        for x, y in knobs:
            d.ellipse(sc(x - r - grow, y - r - grow, x + r + grow, y + r + grow), fill=col)
    shade = (212, 198, 164)
    d.rectangle(sc(44, cy + 3, w - 44, cy + 12), fill=shade)
    for x, y in knobs[1::2]:
        d.chord(sc(x - r, y - r, x + r, y + r), 20, 160, fill=shade)
    d.line(sc(56, cy - 7, 120, cy - 7), fill=(252, 248, 236), width=3 * SS)
    return finish(im)


def p_stand():
    w, h = 270, 64
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(sc(3, 24, 247, 40), radius=5 * SS, fill=INK)
    d.rounded_rectangle(sc(8, 29, 242, 35), radius=3 * SS, fill=(66, 66, 74))
    d.rounded_rectangle(sc(110, 26, 150, 38), radius=3 * SS, fill=INK)                 # Klemmring der Teleskopstange
    d.rounded_rectangle(sc(113, 28, 147, 36), radius=2 * SS, fill=(48, 48, 54))
    for k, y in enumerate((16, 44, 50)):                                               # eingeklappte Beine
        d.line(sc(18, y, 104, 32 + (y - 32) * 0.25), fill=INK, width=7 * SS)
        d.line(sc(18, y, 104, 32 + (y - 32) * 0.25), fill=(82, 82, 92), width=3 * SS)
        d.ellipse(sc(12, y - 5, 24, y + 5), fill=INK)
        d.ellipse(sc(15, y - 3, 21, y + 3), fill=(58, 58, 64))
    d.rounded_rectangle(sc(236, 18, 264, 46), radius=6 * SS, fill=INK)                 # Messingklemme oben
    d.rounded_rectangle(sc(240, 22, 260, 42), radius=4 * SS, fill=(196, 152, 70))
    d.rectangle(sc(240, 34, 260, 42), fill=(160, 118, 50))
    d.line(sc(30, 30, 100, 30), fill=(120, 120, 132), width=SS)
    return finish(im)


def p_hatch():
    w, h = 380, 330
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(sc(2, 2, w - 2, h - 2), radius=16 * SS, fill=INK)
    d.rounded_rectangle(sc(7, 7, w - 7, h - 7), radius=12 * SS, fill=(84, 80, 84))
    rng = np.random.default_rng(13)
    for row in range(8):                                                               # Mauerwerk
        y0 = 7 + row * 40
        d.line(sc(9, y0, w - 9, y0), fill=(52, 48, 52), width=3 * SS)
        off = 0 if row % 2 else 34
        for x in range(off, w, 68):
            d.line(sc(x, y0, x, min(h - 9, y0 + 40)), fill=(52, 48, 52), width=3 * SS)
        for _ in range(6):
            x, y = rng.uniform(16, w - 16), rng.uniform(y0 + 6, y0 + 34)
            d.ellipse(sc(x - 2, y - 2, x + 2, y + 2), fill=(70, 66, 70))
    fx0, fy0, fx1, fy1 = 40, 28, w - 40, h - 28
    d.rectangle(sc(fx0 - 5, fy0 - 5, fx1 + 5, fy1 + 5), fill=INK)
    d.rectangle(sc(fx0, fy0, fx1, fy1), fill=(92, 58, 34))
    d.rectangle(sc(fx0, fy1 - 12, fx1, fy1), fill=(70, 44, 26))
    for k in range(1, 4):                                                              # Maserung
        d.line(sc(fx0 + 6, fy0 + k * 6, fx1 - 6, fy0 + k * 6 + 1), fill=(78, 48, 28), width=SS)
    sx0, sy0, sx1, sy1 = fx0 + 30, fy0 + 30, fx1 - 30, fy1 - 30
    d.rectangle(sc(sx0 - 4, sy0 - 4, sx1 + 4, sy1 + 4), fill=INK)
    d.rectangle(sc(sx0, sy0, sx1, sy1), fill=(20, 16, 17))
    d.polygon([(x * SS, y * SS) for x, y in [(sx0, sy0), (sx1, sy0), (sx1 - 34, sy0 + 30), (sx0 + 34, sy0 + 30)]], fill=(34, 27, 26))
    d.polygon([(x * SS, y * SS) for x, y in [(sx0, sy0), (sx0 + 34, sy0 + 30), (sx0 + 34, sy1 - 30), (sx0, sy1)]], fill=(28, 22, 22))
    d.rectangle(sc(sx0 + 34, sy0 + 30, sx1 - 34, sy1 - 30), fill=(10, 8, 9))
    for cx, cy, fx, fy in ((fx0, fy0, 1, 1), (fx1, fy0, -1, 1), (fx0, fy1, 1, -1), (fx1, fy1, -1, -1)):   # Eisenwinkel
        pts = [(cx, cy), (cx + fx * 46, cy), (cx + fx * 46, cy + fy * 14), (cx + fx * 14, cy + fy * 14), (cx + fx * 14, cy + fy * 46), (cx, cy + fy * 46)]
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=INK)
        pts2 = [(cx + fx * 3, cy + fy * 3), (cx + fx * 43, cy + fy * 3), (cx + fx * 43, cy + fy * 11), (cx + fx * 11, cy + fy * 11),
                (cx + fx * 11, cy + fy * 43), (cx + fx * 3, cy + fy * 43)]
        d.polygon([(x * SS, y * SS) for x, y in pts2], fill=(96, 70, 54))
        for ox, oy in ((30, 7), (7, 30)):
            x, y = cx + fx * ox, cy + fy * oy
            d.ellipse(sc(x - 3, y - 3, x + 3, y + 3), fill=(150, 110, 80))
    web = (210, 206, 200, 150)                                                         # Spinnweben in zwei Ecken des Schachts
    for (cx, cy, fx, fy) in ((sx0, sy0, 1, 1), (sx1, sy0, -1, 1)):
        for k in range(5):
            a = k / 4 * np.pi / 2
            d.line(sc(cx, cy, cx + fx * 54 * np.cos(a), cy + fy * 54 * np.sin(a)), fill=web, width=SS)
        for r in (16, 30, 44):
            pts = [(cx + fx * r * np.cos(k / 8 * np.pi / 2), cy + fy * r * np.sin(k / 8 * np.pi / 2)) for k in range(9)]
            d.line([(x * SS, y * SS) for x, y in pts], fill=web, width=SS)
    return finish(im)


def p_crate():
    w, h = 160, 140
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(sc(8, 24, w - 8, h - 2), radius=5 * SS, fill=INK)
    d.rectangle(sc(13, 29, w - 13, 44), fill=(40, 26, 18))                              # Innenseite hinten
    for k in range(3):
        y0 = 46 + k * 30
        d.rectangle(sc(13, y0, w - 13, y0 + 26), fill=(118, 80, 46))
        d.rectangle(sc(13, y0 + 19, w - 13, y0 + 26), fill=(96, 62, 34))
        d.line(sc(13, y0 + 27, w - 13, y0 + 27), fill=INK, width=3 * SS)
        d.line(sc(26, y0 + 9, 60, y0 + 9), fill=(100, 66, 38), width=SS)
    d.rectangle(sc(13, 29, w - 13, 44), outline=None)
    d.rectangle(sc(10, 40, w - 10, 47), fill=INK)
    for x in (13, w - 31):                                                             # Eisenwinkel
        d.rectangle(sc(x, 46, x + 18, h - 6), fill=INK)
        d.rectangle(sc(x + 3, 49, x + 15, h - 9), fill=(80, 78, 84))
        for y in (60, 92, 122):
            d.ellipse(sc(x + 6, y - 3, x + 12, y + 3), fill=(140, 136, 140))
    return finish(im)


def p_bucket():
    w, h = 160, 140
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.arc(sc(30, 4, w - 30, 74), 190, 350, fill=INK, width=7 * SS)                      # Drahtbuegel
    d.arc(sc(30, 4, w - 30, 74), 190, 350, fill=(150, 150, 156), width=3 * SS)
    body = [(18, 40), (w - 18, 40), (w - 34, h - 4), (34, h - 4)]
    d.polygon([(x * SS, y * SS) for x, y in body], fill=INK)
    inner = [(23, 44), (w - 23, 44), (w - 38, h - 8), (38, h - 8)]
    d.polygon([(x * SS, y * SS) for x, y in inner], fill=(142, 144, 146))
    d.polygon([(x * SS, y * SS) for x, y in [(w / 2 + 10, 44), (w - 23, 44), (w - 38, h - 8), (w / 2 + 4, h - 8)]], fill=(116, 118, 122))
    for y in (78, 108):
        d.line(sc(26 + (y - 44) * 0.24, y, w - 26 - (y - 44) * 0.24, y), fill=(96, 98, 102), width=3 * SS)
    d.ellipse(sc(14, 30, w - 14, 54), fill=INK)
    d.ellipse(sc(19, 34, w - 19, 50), fill=(156, 98, 56))                              # rostiger Rand
    d.ellipse(sc(25, 37, w - 25, 48), fill=(30, 26, 26))
    d.polygon([(x * SS, y * SS) for x, y in [(52, 70), (58, 66), (62, 76)]], fill=(104, 106, 110))   # Delle
    return finish(im)


def p_pumpkin_chunk():
    w, h = 96, 84
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    shell = [(6, 50), (20, 14), (52, 4), (84, 18), (92, 46), (72, 64), (40, 78), (14, 72)]
    d.polygon([(x * SS, y * SS) for x, y in shell], fill=INK)
    inner = [(12, 50), (24, 18), (52, 10), (80, 22), (86, 44), (70, 58), (40, 72), (18, 67)]
    d.polygon([(x * SS, y * SS) for x, y in inner], fill=(232, 120, 30))
    d.polygon([(x * SS, y * SS) for x, y in [(12, 50), (86, 44), (70, 58), (40, 72), (18, 67)]], fill=(198, 92, 22))
    pulp = [(26, 44), (40, 30), (62, 28), (74, 40), (56, 52), (36, 54)]
    d.polygon([(x * SS, y * SS) for x, y in pulp], fill=(250, 196, 86))
    for x, y in ((38, 40), (50, 36), (60, 42), (46, 47)):
        d.ellipse(sc(x - 4, y - 2.5, x + 4, y + 2.5), fill=(252, 244, 220), outline=INK, width=SS)
    d.line(sc(52, 6, 46, 30), fill=(150, 70, 16), width=2 * SS)
    d.line(sc(80, 22, 66, 34), fill=(150, 70, 16), width=2 * SS)
    return finish(im)


# ------------------------------------------------------------------ Kekse (Pillow-Ersatz und rohe Fassung)

def cookie_from_mask(mask, icing, deco=None):
    """Gebackener Keks aus einer Form (L-Maske, SS-fach): dunkle Kontur, goldener Rand, Zuckerguss, Verzierung."""
    m = np.asarray(mask) > 127
    out = np.zeros(m.shape + (4,), np.uint8)
    line = ndimage.binary_dilation(m, structure=disk(3 * SS))
    edge = m
    ice = ndimage.binary_erosion(m, structure=disk(5 * SS))
    out[line] = INK
    out[edge] = (206, 146, 72, 255)
    out[edge & ~ndimage.binary_erosion(m, structure=disk(2 * SS))] = (176, 112, 50, 255)
    out[ice] = (*icing, 255)
    hl = ice & ~ndimage.binary_erosion(ice, structure=disk(2 * SS))
    shade = np.array(icing, np.float32) * np.array((0.9, 0.86, 0.8))   # warme Schattenstufe, kein Grau
    lower = np.zeros_like(ice)
    ys, xs = np.where(ice)
    if len(ys):
        lower[ice & (np.mgrid[0:m.shape[0], 0:m.shape[1]][0] > (ys.min() + ys.max()) / 2 + (ys.max() - ys.min()) * 0.3)] = True
    out[lower] = (*shade.astype(np.uint8), 255)
    out[hl & ~lower] = (*np.clip(np.array(icing) * 1.1 + 18, 0, 255).astype(np.uint8), 255)
    im = Image.fromarray(out, "RGBA")
    if deco:
        deco(ImageDraw.Draw(im))
    return finish(im)


def shape_bat():
    n = 120
    mk = Image.new("L", (n * SS, n * SS), 0)
    d = ImageDraw.Draw(mk)
    pts = [(60, 40), (66, 30), (70, 42), (84, 30), (112, 34), (104, 52), (110, 64), (94, 62), (84, 80), (72, 70), (60, 88),
           (48, 70), (36, 80), (26, 62), (10, 64), (16, 52), (8, 34), (36, 30), (50, 42), (54, 30)]
    d.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    d.ellipse(sc(46, 38, 74, 74), fill=255)

    def deco(dd):
        for x in (54, 66):
            dd.ellipse(sc(x - 3.5, 50, x + 3.5, 57), fill=(250, 246, 236))
        dd.polygon([(x * SS, y * SS) for x, y in [(56, 64), (59, 64), (57.5, 69)]], fill=(250, 246, 236))
        dd.polygon([(x * SS, y * SS) for x, y in [(61, 64), (64, 64), (62.5, 69)]], fill=(250, 246, 236))
    return mk, (40, 34, 44), deco


def shape_pumpkin():
    n = 120
    mk = Image.new("L", (n * SS, n * SS), 0)
    d = ImageDraw.Draw(mk)
    for x0, x1 in ((14, 70), (50, 106), (30, 90)):
        d.ellipse(sc(x0, 30, x1, 104), fill=255)
    d.rounded_rectangle(sc(52, 12, 68, 36), radius=4 * SS, fill=255)

    def deco(dd):
        dd.rounded_rectangle(sc(54, 15, 66, 34), radius=3 * SS, fill=(86, 150, 62))
        face = (70, 36, 20)
        dd.polygon([(x * SS, y * SS) for x, y in [(36, 62), (50, 62), (43, 50)]], fill=face)
        dd.polygon([(x * SS, y * SS) for x, y in [(70, 62), (84, 62), (77, 50)]], fill=face)
        dd.polygon([(x * SS, y * SS) for x, y in [(34, 74), (86, 74), (78, 88), (68, 82), (60, 90), (52, 82), (42, 88)]], fill=face)
        for x in (32, 88):
            dd.arc(sc(x - 18, 40, x + 18, 100), 250 if x < 60 else 290, 110 if x < 60 else 70, fill=(200, 96, 24), width=2 * SS)
    return mk, (240, 128, 34), deco


def shape_ghost():
    n = 120
    mk = Image.new("L", (n * SS, n * SS), 0)
    d = ImageDraw.Draw(mk)
    d.ellipse(sc(26, 8, 94, 76), fill=255)
    d.rectangle(sc(26, 42, 94, 98), fill=255)
    for k in range(4):
        x = 26 + k * 17
        d.ellipse(sc(x, 88, x + 17, 108), fill=255)
    d.ellipse(sc(10, 50, 34, 66), fill=255)                                            # Arme
    d.ellipse(sc(86, 50, 110, 66), fill=255)

    def deco(dd):
        for x in (48, 72):
            dd.ellipse(sc(x - 6, 34, x + 6, 50), fill=(30, 26, 32))
            dd.ellipse(sc(x - 3, 37, x, 41), fill=(250, 250, 250))
        dd.ellipse(sc(55, 56, 65, 68), fill=(30, 26, 32))
    return mk, (246, 244, 236), deco


def shape_bone():
    n = 120
    mk = Image.new("L", (n * SS, n * SS), 0)
    d = ImageDraw.Draw(mk)
    d.rounded_rectangle(sc(28, 46, 92, 74), radius=8 * SS, fill=255)
    for x, y in ((24, 44), (24, 76), (96, 44), (96, 76)):
        d.ellipse(sc(x - 17, y - 17, x + 17, y + 17), fill=255)
    return mk, (246, 244, 236), None


def mask_of(im):
    """Groesste zusammenhaengende Flaeche eines freigestellten Motivs (der Keks, nicht Kruemel daneben)."""
    a = np.asarray(im.convert("RGBA"))
    solid = a[..., 3] > 160
    lab, n = ndimage.label(solid)
    if n == 0:
        return solid
    big = 1 + int(np.argmax(ndimage.sum(solid, lab, range(1, n + 1))))
    return ndimage.binary_fill_holes(lab == big)


def raw_from(done):
    """Rohe Fassung in gleicher Form: heller Teig, dunklere Teigkante, Mehlstaub (wie tools/gen_bake_task.py im Cold Case)."""
    shape = mask_of(done)
    h, w = shape.shape
    inner = ndimage.binary_erosion(shape, structure=disk(3))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    raw = np.zeros((h, w, 4), np.float32)
    raw[shape] = INK
    light = np.clip(1.05 - 0.16 * (xx / w + yy / h), 0.86, 1.05)
    rim = inner & ~ndimage.binary_erosion(inner, structure=disk(3))
    col = DOUGH[None, None, :] * light[..., None]
    col[rim] *= 0.88
    rng = np.random.default_rng(w * 31 + h)
    speck = ndimage.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 1.2) > 0.6
    col[speck & inner & ~rim] = (250, 238, 210)
    raw[inner, :3] = col[inner]
    # weiche Kante: ein Pixel Kontur um die Form mit der Deckkraft des gebackenen Kekses
    a = np.asarray(done.convert("RGBA"))[..., 3].astype(np.float32)
    ring = ndimage.binary_dilation(shape, structure=disk(1)) & ~shape
    raw[ring] = INK
    raw[ring, 3] = a[ring]
    return Image.fromarray(np.clip(raw, 0, 255).astype(np.uint8), "RGBA")


def to_cookie_size(im):
    im = S.trim(im.convert("RGBA"))
    k = COOKIE / max(im.size)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def cutter_from(raw):
    """Ausstecher aus Blech in der Form des ersten Kekses (96 x 96), folgt beim Ausstechen der Maus."""
    n = 96
    shape = mask_of(raw)
    big = Image.fromarray((shape * 255).astype(np.uint8), "L")
    k = 80 / max(big.size)
    big = big.resize((round(big.width * k * SS), round(big.height * k * SS)), Image.LANCZOS)
    m = np.zeros((n * SS, n * SS), bool)
    ox, oy = (n * SS - big.width) // 2, (n * SS - big.height) // 2
    m[oy:oy + big.height, ox:ox + big.width] = np.asarray(big) > 127
    outer = ndimage.binary_dilation(m, structure=disk(5 * SS)) & ~ndimage.binary_erosion(m, structure=disk(3 * SS))
    metal = ndimage.binary_dilation(m, structure=disk(3 * SS)) & ~ndimage.binary_erosion(m, structure=disk(1 * SS))
    shine = ndimage.binary_dilation(m, structure=disk(2 * SS)) & ~m
    yy = np.mgrid[0:n * SS, 0:n * SS][0]
    out = np.zeros((n * SS, n * SS, 4), np.uint8)
    out[outer] = INK
    out[metal] = (190, 196, 206, 255)
    out[metal & (yy > n * SS * 0.55)] = (156, 162, 174, 255)
    out[shine & (yy < n * SS * 0.45)] = (236, 240, 246, 255)
    im = finish(Image.fromarray(out, "RGBA"))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 70), (3, 4), im.getchannel("A").filter(ImageFilter.GaussianBlur(1.5)))
    sh.alpha_composite(im)
    return sh


def board():
    """Backbrett aus dunklem Nussbaum mit ausgerolltem Teig (330 x 260)."""
    w, h = 330, 260
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(sc(4, 4, w - 4, h - 4), radius=22 * SS, fill=INK)
    d.rounded_rectangle(sc(10, 10, w - 10, h - 10), radius=17 * SS, fill=(92, 56, 34))
    d.rounded_rectangle(sc(10, 10, w - 10, h - 22), radius=17 * SS, fill=(118, 74, 44))
    rng = np.random.default_rng(7)
    for k in range(9):
        y = 22 + k * 24 + rng.integers(-4, 5)
        d.line(sc(26, y, w - 26, y + rng.integers(-3, 4)), fill=(100, 62, 36), width=2 * SS)
    d.ellipse(sc(282, 208, 298, 222), fill=(80, 48, 28))                                # Astloch
    t = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    rx, ry = 143 + 6 * np.sin(3 * t + 0.4) + 4 * np.sin(7 * t), 107 + 5 * np.sin(4 * t + 1.1) + 3 * np.sin(9 * t)
    sup = 4.2
    cx = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / sup)
    cy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / sup)
    d.polygon([((w / 2 + rx[i] * cx[i]) * SS, (h / 2 - 4 + ry[i] * cy[i]) * SS) for i in range(len(t))], fill=INK)
    d.polygon([((w / 2 + (rx[i] - 6) * cx[i]) * SS, (h / 2 - 4 + (ry[i] - 6) * cy[i]) * SS) for i in range(len(t))], fill=(214, 172, 116))
    d.polygon([((w / 2 + (rx[i] - 6) * cx[i]) * SS, (h / 2 - 9 + (ry[i] - 9) * cy[i]) * SS) for i in range(len(t))], fill=tuple(int(v) for v in DOUGH))
    for _ in range(70):                                                                # Mehl und Zimt
        x, y, r = rng.uniform(30, w - 30), rng.uniform(26, h - 36), rng.uniform(1.0, 2.6)
        col = (252, 242, 220, 190) if rng.random() < 0.8 else (150, 86, 40, 170)
        d.ellipse(sc(x - r, y - r, x + r, y + r), fill=col)
    return finish(im)


def tray():
    """Altes schwarzes Backblech mit Backpapier (250 x 230)."""
    w, h = 250, 230
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(sc(3, 3, w - 3, h - 3), radius=20 * SS, fill=INK)
    d.rounded_rectangle(sc(9, 9, w - 9, h - 9), radius=15 * SS, fill=(52, 48, 54))
    d.rounded_rectangle(sc(9, 9, w - 9, h - 20), radius=15 * SS, fill=(78, 74, 82))
    d.rounded_rectangle(sc(20, 19, w - 20, h - 27), radius=9 * SS, fill=(34, 30, 34))
    d.rounded_rectangle(sc(25, 24, w - 25, h - 31), radius=6 * SS, fill=(222, 202, 166))
    d.rounded_rectangle(sc(25, 24, w - 25, h - 46), radius=6 * SS, fill=(234, 218, 186))
    d.line(sc(34, 16, 92, 16), fill=(130, 126, 136), width=3 * SS)
    d.line(sc(w - 36, h - 40, w - 60, h - 62), fill=(214, 192, 152), width=2 * SS)       # Knick im Papier
    return finish(im)


# ------------------------------------------------------------------ Szene

def rounded_mask(w, h, r):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def scene(raw, keep=0.5, bright=0.86):
    """Szenenbild im Tafelrahmen (644 x 400), gedaempft wie die Szenen der Gruppen A bis C."""
    src = raw_path(raw)
    if not os.path.exists(src):
        print(f"FEHLT (Szene bleibt weg, der Baustein zeigt dann nur die Tafel): {raw}")
        return None
    sw, shh = 644, 400
    im = Image.open(src).convert("RGB")
    m = 10
    im = im.crop((m, m, im.width - m, im.height - m))
    hh = round(im.width * shh / sw)
    y0 = round((im.height - hh) * keep)
    im = im.crop((0, y0, im.width, y0 + hh)).resize((sw, shh), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(0.8)
    im = ImageEnhance.Contrast(im).enhance(0.88)
    im = ImageEnhance.Brightness(im).enhance(bright)
    yy, xx = np.mgrid[0:shh, 0:sw].astype(np.float32)
    dx, dy = (xx - sw / 2) / (sw / 2), (yy - shh / 2) / (shh / 2)
    vig = np.clip(0.76 + 0.24 * (1 - np.minimum(1.0, dx * dx * 0.7 + dy * dy * 0.9)), 0, 1)
    im = Image.fromarray((np.asarray(im).astype(np.float32) * vig[..., None]).astype(np.uint8), "RGB")
    out = Image.new("RGBA", (sw, shh), (0, 0, 0, 0))
    out.paste(im, (0, 0), rounded_mask(sw, shh, 18))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((1, 1, sw - 2, shh - 2), 18, outline=INK, width=5)
    d.rounded_rectangle((6, 6, sw - 7, shh - 7), 14, outline=(255, 220, 170, 40), width=1)
    return out


# ------------------------------------------------------------------ Vorschau (Lage wie im Baustein, 100 px je Einheit)

def put(sheet, im, x, y, angle=0.0, scale=1.0, ox=0):
    if im is None:
        return
    if scale != 1.0:
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    sheet.alpha_composite(im, (int(ox + 360 + x * 100 - im.width / 2), int(260 - y * 100 - im.height / 2)))


def preview(dst):
    o = lambda f: Image.open(f).convert("RGBA") if os.path.exists(f) else None  # noqa: E731
    panel = o(os.path.join(OUT, "task_villa_panel.png"))
    sheet = Image.new("RGBA", (2160, 520), (26, 20, 22, 255))
    # Schritt 0 oben
    put(sheet, panel, 0, 0)
    put(sheet, o(target("chute", "scene0")), 0, -0.03)
    put(sheet, o(target("chute", "hatch")), 0, -0.15)
    for k, (x, y, a) in enumerate([(-0.2, -0.85, 20), (0.15, -0.4, -25), (-0.1, 0.0, 28), (0.2, 0.42, -18), (-0.15, 0.82, 14)]):
        p = o(target("chute", f"piece{k % 3}"))
        put(sheet, p, x, -0.15 + y, a, 245 / p.width if p else 1)
    # Schritt 1 unten
    put(sheet, panel, 0, 0, ox=720)
    put(sheet, o(os.path.join(OUT, "task_hm_measure_scene.png")), 0, -0.03, ox=720)
    for c, side in ((0, -1), (1, 1)):
        put(sheet, o(target("chute", f"bin{c}")), side * 1.95, -1.3, ox=720)
    it = o(target("chute", "item1"))
    if it:
        put(sheet, it, 0, 1.0, 0, min(85 / max(it.size), 1), ox=720)
    bone = o(target("chute", "item0"))
    if bone:
        put(sheet, bone, -1.2, -0.3, 90, 85 / bone.width, ox=720)
    # Backen
    put(sheet, panel, 0, 0, ox=1440)
    put(sheet, o(target("bake", "board")), -1.55, 0.1, ox=1440)
    put(sheet, o(target("bake", "tray")), 2.05, 0.1, ox=1440)
    spots = [(-0.72, 0.55), (0.72, 0.55), (-0.72, -0.55), (0.72, -0.55)]
    slots = [(-0.55, 0.48), (0.55, 0.48), (-0.55, -0.48), (0.55, -0.48)]
    for i in range(4):
        sfx = "" if i == 0 else f"_{i}"
        raw, done = o(target("bake", "raw" + sfx)), o(target("bake", "done" + sfx))
        put(sheet, raw, -1.55 + spots[i][0], 0.1 + spots[i][1], ox=1440)
        put(sheet, done if i % 2 else raw, 2.05 + slots[i][0], 0.1 + slots[i][1], ox=1440)
    put(sheet, o(target("bake", "cutter")), -1.55 + spots[2][0] + 0.2, 0.1 + spots[2][1] + 0.15, ox=1440)
    sheet.convert("RGB").save(dst)
    print(f"Vorschau {dst}")


# ------------------------------------------------------------------ Ablauf

def main():
    os.makedirs(RAW, exist_ok=True)
    made = []
    ch = sheet_parts("hd_chute_sheet", ["broom", "femur", "stand", "crate", "bucket", "hatch"])
    bk = sheet_parts("hd_bake_sheet", ["c_bat", "c_pumpkin", "c_ghost", "c_bone", "pchunk", "plid"])
    ch = {k: desaturate_edges(v) for k, v in ch.items()}
    bk = {k: desaturate_edges(v) for k, v in bk.items()}

    # chute, Schritt 0: Hexenbesen, Requisitenknochen, Scheinwerferstativ im Schacht hinter der Holzklappe
    femur = length(ch["femur"], 270) if "femur" in ch else p_bone()
    made.append(save(length(ch["broom"], 270) if "broom" in ch else p_broom(), target("chute", "piece0")))
    made.append(save(femur, target("chute", "piece1")))
    made.append(save(length(ch["stand"], 270) if "stand" in ch else p_stand(), target("chute", "piece2")))
    made.append(save(framed(fit(ch["hatch"], 380, 330, "mitte")) if "hatch" in ch else p_hatch(), target("chute", "hatch")))
    # Schritt 1: Knochen in die Requisitenkiste, Kuerbisreste in den Eimer
    made.append(save(femur, target("chute", "item0")))
    chunk = bk.get("pchunk")
    made.append(save(fit(chunk, 90, 80, "mitte") if chunk is not None else p_pumpkin_chunk(), target("chute", "item1")))
    made.append(save(fit(ch["crate"], 160, 140, "unten") if "crate" in ch else p_crate(), target("chute", "bin0")))
    made.append(save(fit(ch["bucket"], 160, 140, "unten") if "bucket" in ch else p_bucket(), target("chute", "bin1")))
    sc0 = scene("hd_scene_fireplace", 0.55, 0.86)
    if sc0 is not None:
        made.append(save(sc0, target("chute", "scene0")))

    # bake: Fledermaus, Kuerbis, Gespenst, Knochen
    shapes = [shape_bat, shape_pumpkin, shape_ghost, shape_bone]
    names = ["c_bat", "c_pumpkin", "c_ghost", "c_bone"]
    raws = []
    for i, (fn, nm) in enumerate(zip(shapes, names)):
        sfx = "" if i == 0 else f"_{i}"
        if nm in bk:
            done = to_cookie_size(bk[nm])
        else:
            mk, icing, deco = fn()
            done = to_cookie_size(cookie_from_mask(mk, icing, deco))
        raw = raw_from(done)
        raws.append(raw)
        made.append(save(raw, target("bake", "raw" + sfx)))
        made.append(save(done, target("bake", "done" + sfx)))
    made.append(save(board(), target("bake", "board")))
    made.append(save(tray(), target("bake", "tray")))
    made.append(save(cutter_from(raws[0]), target("bake", "cutter")))

    S.blick(os.path.join(RAW, "hd_alle.png"), made)
    preview(os.path.join(RAW, "hd_vorschau.png"))


if __name__ == "__main__":
    main()
