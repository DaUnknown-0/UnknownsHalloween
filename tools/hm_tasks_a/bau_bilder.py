# bau_bilder.py - alle Minispiel-Bilder der Gruppe A fuer Hollowmere Manor (Halloween) erzeugen:
# UnknownsHalloween/Resources/villa/task_hm_<art>_<teil>.png. Quellen:
#   - Rohbilder vom lokalen Modell MiniMax H3 in _rework/winter/roh/HA (gen_all.sh, Prompts p_<name>.txt), freigestellt
#     und mit gleichen Massen und Ankern wie die Teile des Bausteins eingepasst;
#   - mit Pillow gezeichnet, was genau sitzen muss (VU-Meter mit den Feldern des Bausteins, Raumbilder der Stecktafel);
#   - themenneutrale Teile (Rolle, Reglerkappe, Dampf, Buchse, Stecker, Karte, Hebel, Platte, Tafel) aus den fertigen
#     Bildern des Winter-Satzes (UnknownsColdCase/Resources/wmanor, nur gelesen), an die Farbwelt der Villa angepasst.
# Fehlende Rohbilder werden uebersprungen.
#   python bau_bilder.py            alles
#   python bau_bilder.py <art> ...  nur diese Arten (tapedeck sack bulbs signature wallsafe moodlight boilers patchboard)
#   python bau_bilder.py blick      zusaetzlich Kontaktblaetter je Art nach _rework/winter/roh/HA/blick_<art>.png
# Massstab 100 px je Einheit.

import colorsys
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TOR = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ROH = os.path.join(TOR, "_rework", "winter", "roh", "HA")
OUT = os.path.join(TOR, "UnknownsHalloween", "Resources", "villa")
WM = os.path.join(TOR, "UnknownsColdCase", "Resources", "wmanor")
sys.path.insert(0, os.path.join(TOR, "_rework", "winter", "tools"))
import schnitt as S  # noqa: E402

G = S.G
INK = (34, 24, 22)
K = 8                                   # Ueberabtastung beim Zeichnen
made = {}


# ================================================================ Helfer

def fit(im, w, h, anchor="mitte"):
    """Freigestelltes Motiv seitenrichtig in eine Leinwand w x h (transparenter Rand)."""
    im = S.trim(im.convert("RGBA"))
    k = min(w / im.width, h / im.height)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = h - im.height if anchor == "unten" else (h - im.height) // 2
    out.alpha_composite(im, ((w - im.width) // 2, y))
    return out


def hang(im, w, h, body_h):
    """Haengendes Motiv (Fassung oben): auf volle Breite w und Hoehe body_h strecken, an die Oberkante der Leinwand w x h."""
    im = S.trim(im.convert("RGBA")).resize((w, body_h), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(im, (0, 0))
    return out


def defringe(im):
    """Halbdurchsichtige Randpixel und Magenta-Schimmer am Umriss auf die Konturfarbe setzen."""
    im = im.copy()
    a = im.getchannel("A")
    edge = a.point(lambda v: 255 if v <= 8 else 0).filter(ImageFilter.MaxFilter(5))
    px, ep = im.load(), edge.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            if al == 0 or not ep[x, y]:
                continue
            pink = r > 120 and b > 100 and g < min(r, b) - 50
            if al < 250 or pink:
                px[x, y] = INK + (al,)
    return im


def save(kind, part, im, fringe=True):
    name = f"task_hm_{kind}_{part}.png"
    if fringe:
        im = defringe(im)
    im.save(os.path.join(OUT, name))
    made.setdefault(kind, []).append(os.path.join(OUT, name))
    print(f"{name} {im.width}x{im.height}")


def sheet(raw, cols, rows):
    p = os.path.join(ROH, raw + ".png")
    if not os.path.exists(p):
        print(f"fehlt: {raw}.png")
        return None
    return G.cut_local(p, cols, rows)


def single(raw):
    p = os.path.join(ROH, raw + ".png")
    if not os.path.exists(p):
        print(f"fehlt: {raw}.png")
        return None
    im, _ = G.key_bg(Image.open(p))
    return S.trim(im)


def raw_scene(raw):
    p = os.path.join(ROH, raw + ".png")
    if not os.path.exists(p):
        print(f"fehlt: {raw}.png")
        return None
    im = Image.open(p).convert("RGB")
    m = 10                                   # Rand, den H3 manchmal hell malt
    return im.crop((m, m, im.width - m, im.height - m))


def winter(name):
    return Image.open(os.path.join(WM, f"task_wm_{name}.png")).convert("RGBA")


def cover(im, w, h, keep=0.5):
    """Szene auf w x h zuschneiden (fuellend); keep = senkrechte Lage des Ausschnitts (0 oben, 1 unten)."""
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - w) // 2, round((im.height - h) * keep)
    return im.crop((x, y, x + w, y + h))


def rounded_mask(w, h, r, inset=0):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((inset * 2, inset * 2, w * 2 - 1 - inset * 2, h * 2 - 1 - inset * 2), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def framed_scene(im, w, h, r, color=0.8, contrast=0.9, bright=0.85, vignette=True):
    """Szenenbild im Tafelrahmen: ruhiger und etwas dunkler als die Motive, Vignette, runde Ecken, dunkle Kontur."""
    im = cover(im, w, h) if im.size != (w, h) else im
    im = ImageEnhance.Color(im).enhance(color)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Brightness(im).enhance(bright)
    if vignette:
        vig = Image.new("L", (w, h), 0)
        vp = vig.load()
        for y in range(h):
            for x in range(w):
                dx, dy = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2)
                vp[x, y] = int(255 * min(1.0, 0.76 + 0.24 * (1 - min(1.0, dx * dx * 0.7 + dy * dy * 0.9))))
        im = Image.composite(im, Image.new("RGB", (w, h), (0, 0, 0)), vig)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(im, (0, 0), rounded_mask(w, h, r))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((1, 1, w - 2, h - 2), r, outline=INK + (255,), width=5)
    d.rounded_rectangle((6, 6, w - 7, h - 7), max(2, r - 4), outline=(255, 225, 180, 40), width=1)
    return out


def shift_hue(im, test, hue, sat=None):
    """Pixel, auf die test(h, s, v) zutrifft, auf einen anderen Farbton setzen (Helligkeit bleibt)."""
    im = im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if test(h * 360, s, v):
                r2, g2, b2 = colorsys.hsv_to_rgb(hue / 360, s if sat is None else sat, v)
                px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
    return im


def grade(im, mul=(1.0, 1.0, 1.0), bright=1.0):
    """Farben eines RGBA-Bilds je Kanal gewichten (waermer, dunkler), Alpha bleibt."""
    r, g, b, a = im.split()
    ch = [c.point(lambda v, f=f * bright: min(255, int(v * f))) for c, f in zip((r, g, b), mul)]
    return Image.merge("RGBA", ch + [a])


class Pen:
    """Zeichnen mit Ueberabtastung in Koordinaten der Zielgroesse; Formen mit dunkler Kontur."""

    def __init__(self, w, h, line=2.4):
        self.w, self.h, self.lw = w, h, line
        self.im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def k(self, *v):
        return [round(x * K) for x in v]

    def poly(self, pts, fill, line=None):
        self.d.polygon([(round(x * K), round(y * K)) for x, y in pts], fill=fill, outline=INK, width=round((line or self.lw) * K))

    def ell(self, x0, y0, x1, y1, fill, line=None):
        self.d.ellipse(self.k(x0, y0, x1, y1), fill=fill, outline=INK if (line or self.lw) > 0 else None, width=round((line or self.lw) * K))

    def rect(self, x0, y0, x1, y1, fill, r=0, line=None):
        lw = self.lw if line is None else line
        self.d.rounded_rectangle(self.k(x0, y0, x1, y1), round(r * K), fill=fill, outline=INK if lw > 0 else None, width=round(lw * K))

    def flat(self, x0, y0, x1, y1, fill, r=0):
        self.d.rounded_rectangle(self.k(x0, y0, x1, y1), round(r * K), fill=fill)

    def fpoly(self, pts, fill):
        self.d.polygon([(round(x * K), round(y * K)) for x, y in pts], fill=fill)

    def fell(self, x0, y0, x1, y1, fill):
        self.d.ellipse(self.k(x0, y0, x1, y1), fill=fill)

    def line(self, pts, fill=INK, width=None):
        self.d.line([(round(x * K), round(y * K)) for x, y in pts], fill=fill, width=round((width or self.lw) * K), joint="curve")

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, width=None):
        self.d.arc(self.k(x0, y0, x1, y1), a0, a1, fill=fill, width=round((width or self.lw) * K))

    def done(self):
        return self.im.resize((self.w, self.h), Image.LANCZOS)


# ================================================================ Farben der Villa

WALNUT = (92, 56, 34, 255)
WALNUT_D = (66, 38, 22, 255)
BRASS = (214, 168, 74, 255)
BRASS_D = (164, 118, 46, 255)
CREAM = (240, 228, 200, 255)
CREAM_D = (214, 198, 162, 255)
STONE = (150, 146, 140, 255)
STONE_D = (112, 108, 104, 255)
DARK = (46, 40, 44, 255)
ORANGE = (236, 128, 40, 255)
ORANGE_D = (186, 88, 26, 255)
FLAME = (255, 204, 70, 255)


# ================================================================ tapedeck

def meter():
    """VU-Meter 240 x 100 wie im Baustein: Drehpunkt (120, 90), Bogen von 145 Grad (leise) bis 35 Grad (laut), Felder bei
    GLo 0,42 / GHi 0,68 / Rot 0,86 (AtlasManorA_TapeDeck.cs). Gehaeuse Nussbaum mit Messingrand, Skala altes Elfenbein."""
    GLO, GHI, RED = 0.42, 0.68, 0.86
    PIV, A0, SWEEP = (120, 90), 145, 110
    w, h = 240, 100
    p = Pen(w, h, 4)
    p.rect(3, 3, w - 3, h - 3, WALNUT, 16)
    p.flat(8, h - 22, w - 8, h - 8, WALNUT_D, 8)
    p.rect(11, 7, w - 11, h - 11, BRASS, 12, 2)
    p.rect(15, 11, w - 15, h - 15, (238, 226, 196, 255), 9, 2.5)

    def ang(v):
        return math.radians(A0 - SWEEP * v)

    def band(v0, v1, r0, r1, col):
        pts = []
        for i in range(25):
            a = ang(v0 + (v1 - v0) * i / 24)
            pts.append((PIV[0] + r1 * math.cos(a), PIV[1] - r1 * math.sin(a)))
        for i in range(24, -1, -1):
            a = ang(v0 + (v1 - v0) * i / 24)
            pts.append((PIV[0] + r0 * math.cos(a), PIV[1] - r0 * math.sin(a)))
        p.poly(pts, col, 2)

    band(0.0, GLO, 66, 71, (150, 146, 150, 255))
    band(GLO, GHI, 62, 74, (96, 180, 84, 255))
    band(GHI, RED, 66, 71, (206, 186, 150, 255))
    band(RED, 1.0, 62, 74, (212, 66, 44, 255))
    for i in range(11):
        a = ang(i / 10)
        r0 = 48 if i % 5 == 0 else 52
        p.line([(PIV[0] + r0 * math.cos(a), PIV[1] - r0 * math.sin(a)), (PIV[0] + 58 * math.cos(a), PIV[1] - 58 * math.sin(a))], INK, 2)
    # zwei Nieten im Messingrand, kleine Fledermaus links unten auf der Skala (Zierde, ausserhalb der Felder)
    for x in (22, w - 22):
        p.ell(x - 3, h - 19, x + 3, h - 13, BRASS_D, 1)
    bx, by = 44, 70
    p.fpoly([(bx - 13, by - 2), (bx - 8, by - 6), (bx - 5, by - 3), (bx - 2, by - 6), (bx, by - 3), (bx + 2, by - 6), (bx + 5, by - 3),
             (bx + 8, by - 6), (bx + 13, by - 2), (bx + 7, by + 1), (bx + 3, by + 4), (bx, by + 2), (bx - 3, by + 4), (bx - 7, by + 1)],
            (70, 56, 64, 200))
    im = p.done()
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle((26, 15, w - 26, 20), 3, fill=(255, 255, 255, 100))
    im.alpha_composite(gl)
    return im


def tapedeck():
    c = sheet("mix", 4, 2)
    if c:
        save("tapedeck", "mic", fit(c[0], 220, 320, "unten"))
        save("tapedeck", "player", fit(c[1], 290, 330, "unten"))
        save("tapedeck", "reel", fit(c[2], 110, 110))
    c = sheet("sigsmall", 3, 2)
    if c:
        save("tapedeck", "note", fit(c[3], 30, 40))
    save("tapedeck", "meter", meter(), False)
    # neutrale Teile: Rolle und Reglerkappe wie im Winter-Satz, Hebelkugel orange statt rot
    save("tapedeck", "roller", grade(winter("tapedeck_roller"), (1.0, 0.92, 0.78), 0.92), False)
    save("tapedeck", "knob", winter("tapedeck_knob"), False)
    lever = shift_hue(winter("tapedeck_lever"), lambda h, s, v: (h < 18 or h > 340) and s > 0.45, 24, 0.85)
    save("tapedeck", "lever", lever, False)


# ================================================================ sack

def sack():
    c = sheet("sack", 4, 2)
    if c:
        save("sack", "open", fit(c[0], 210, 250, "unten"))
        save("sack", "closed", fit(c[1], 160, 190, "unten"))
        for i in range(5):
            save("sack", f"item{i}", fit(c[2 + i], 85, 75))
        # Abwurf fuellt die Flaeche ganz (leicht in die Hoehe gezogen): der Schatten des Bausteins liegt unter der
        # Bildunterkante, der Sack fliegt 0,8 ueber der Mitte hinein (unter die offene Klappe)
        save("sack", "chute", framed_chute(S.trim(c[7].convert("RGBA")).resize((180, 240), Image.LANCZOS)), False)
    im = raw_scene("yard")
    if im:
        save("sack", "scene", framed_scene(im, 644, 400, 18, 0.8, 0.9, 0.82), False)


def framed_chute(src):
    """Abwurf als abgerundetes Mauerstueck mit Kontur und leichter Abdunklung zum Rand (wie im Winter-Satz)."""
    w, h = src.size
    src = defringe(src)
    m = rounded_mask(w, h, 22, inset=3)
    src.putalpha(ImageChops.multiply(src.getchannel("A"), m))
    vig = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vig).rounded_rectangle((0, 0, w - 1, h - 1), 22, outline=110, width=14)
    vig = vig.filter(ImageFilter.GaussianBlur(7))
    dark = Image.new("RGBA", (w, h), (24, 20, 26, 255))
    dark.putalpha(ImageChops.multiply(vig, ImageChops.multiply(m, src.getchannel("A"))))
    src.alpha_composite(dark)
    return src


# ================================================================ bulbs

def bulbs():
    im = single("rail")
    if im:
        save("bulbs", "rail", fit(im, 680, 124))
    c = sheet("mix", 4, 2)
    if c:
        # Birne hell zum Einfaerben (der Baustein toent sie je Fassung), durchgebrannt, Ersatzkiste
        # Kuerbisbirnen sind breiter als hoch: leicht in die Laenge gezogen, Schraubsockel an der Oberkante (dort sitzt die
        # Fassung; der Baustein setzt die Birne 0,34 unter die Fassung, Bildmitte = 0,30 unter der Oberkante)
        save("bulbs", "bulb", hang(c[3], 30, 60, 42))
        save("bulbs", "dead", hang(c[4], 30, 60, 42))
        save("bulbs", "box", fit(c[5], 150, 90))
    c = sheet("sigsmall", 3, 2)
    if c:
        save("bulbs", "plug", fit(c[4], 50, 50))
        save("bulbs", "cap", fit(c[5], 28, 24))


# ================================================================ signature

def signature():
    c = sheet("sigsmall", 3, 2)
    if c:
        save("signature", "ink", fit(c[0], 80, 80))
        save("signature", "quill", fit(c[1], 110, 110))
        save("signature", "blotter", fit(c[2], 130, 88))
    im = single("book")
    if im:
        # die Mappe ist schmaler als das Buch des Bausteins: auf die volle Flaeche strecken, sonst laege das Ende der
        # Unterschriftslinie (x 2,75) neben dem Papier
        save("signature", "book", S.trim(im).resize((630, 370), Image.LANCZOS))


# ================================================================ wallsafe

def wallsafe():
    c = sheet("wallsafe", 4, 2)
    if c:
        save("wallsafe", "painting", fit(c[0], 240, 225))
        save("wallsafe", "safe", fit(c[1], 230, 230))
        save("wallsafe", "open", fit(c[2], 230, 230))
        save("wallsafe", "lamp", fit(c[3], 100, 160, "unten"))
        save("wallsafe", "book", fit(c[4], 110, 85))
        save("wallsafe", "bookopen", fit(c[5], 130, 85))
        save("wallsafe", "note", fit(c[6], 130, 95))
        save("wallsafe", "dial", fit(c[7], 150, 150))
    c = sheet("symbols", 3, 2)
    if c:
        # 0..2 bilden den Code (Kuerbis, Fledermaus, Totenkopf), 3..5 Blindwerte (Mond, Kerze, Trank)
        for i, s in enumerate(c):
            save("wallsafe", f"sym{i}", fit(s, 60, 60))


# ================================================================ moodlight: Grundbild und drei Lichtebenen aus einer Szene

# Lage der Lichter in der Szene (Anteile der Breite/Hoehe: Mitte x, Mitte y, Halbachse x, Halbachse y), aus dem Rohbild
# abgelesen: Key = Kerzenleuchter links, Fill = Mondfenster Mitte, Back = Hexenkessel rechts.
MOOD = {"key": (0.13, 0.32, 0.28, 0.55), "fill": (0.5, 0.36, 0.3, 0.62), "back": (0.82, 0.62, 0.28, 0.5)}


def moodlight():
    im = raw_scene("hall")
    if not im:
        return
    lit = cover(im, 300, 200).convert("RGB")
    W, H = lit.size

    def radial(cx, cy, rx, ry, power):
        m = Image.new("L", (W, H), 0)
        px = m.load()
        for y in range(H):
            for x in range(W):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                px[x, y] = int(255 * max(0.0, 1.0 - d ** 0.5) ** power)
        return m

    def tinted(rgb):
        return Image.merge("RGB", [ch.point(lambda v, f=f: min(255, int(v * f))) for ch, f in zip(lit.split(), rgb)])

    frame = rounded_mask(W, H, 10)
    # Grundbild: dunkel und kuehl, Rahmenkontur
    base = Image.merge("RGB", [ch.point(lambda v, f=f: int(v * f)) for ch, f in zip(lit.split(), (0.2, 0.18, 0.26))]).convert("RGBA")
    base.putalpha(frame)
    ImageDraw.Draw(base).rounded_rectangle((0, 0, W - 1, H - 1), 10, outline=INK + (255,), width=4)
    save("moodlight", "base", base, False)
    # der Baustein toent die Ebenen (Key warm, Fill blau, Back gruen); die Ebenen bleiben deshalb nahe am Originalbild
    cols = {"key": (1.2, 1.0, 0.75), "fill": (0.85, 0.95, 1.2), "back": (0.95, 1.15, 0.85)}
    for k, (cx, cy, rx, ry) in MOOD.items():
        mask = radial(cx * W, cy * H, rx * W, ry * H, 1.2 if k == "fill" else 1.5)
        layer = tinted(cols[k]).convert("RGBA")
        layer.putalpha(ImageChops.multiply(mask, frame))
        save("moodlight", k, layer, False)


# ================================================================ boilers

def boilers():
    im = raw_scene("pipes")
    if im:
        save("boilers", "pipes", framed_scene(im, 660, 390, 16, 0.85, 0.92, 0.8), False)
    c = sheet("mix", 4, 2)
    if c:
        save("boilers", "wheel", fit(c[6], 130, 130))
        save("boilers", "gauge", fit(c[7], 150, 150))
    save("boilers", "steam", winter("boilers_steam"), False)


# ================================================================ patchboard: neutrale Teile und Raumbilder

def cobweb(im, cx, cy, r, ang0, ang1, alpha=150):
    """Spinnweben in eine Ecke zeichnen (Faeden und Querboegen, duenn, hellgrau)."""
    w, h = im.size
    lay = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    col = (226, 222, 214, alpha)
    rays = [ang0 + (ang1 - ang0) * i / 5 for i in range(6)]
    for a in rays:
        d.line([(cx * 4, cy * 4), ((cx + r * math.cos(math.radians(a))) * 4, (cy + r * math.sin(math.radians(a))) * 4)], fill=col, width=4)
    for k in (0.3, 0.52, 0.74, 0.95):
        pts = []
        for a in rays:
            rr = r * k * (0.92 if rays.index(a) % 2 else 1.0)
            pts.append(((cx + rr * math.cos(math.radians(a))) * 4, (cy + rr * math.sin(math.radians(a))) * 4))
        d.line(pts, fill=col, width=3)
    im.alpha_composite(lay.resize((w, h), Image.LANCZOS))
    return im


def board():
    b = grade(winter("patchboard_board"), (0.9, 0.82, 0.78), 0.86)
    w, h = b.size
    return cobweb(b, w - 9, 9, 70, 90, 180, 175)


def icon(name):
    """Raumbild 56 x 56 der Stecktafel, gezeichnet (klar lesbar, dicke Kontur, eine Schattenstufe)."""
    p = Pen(56, 56, 2.4)
    if name == "radio":                      # Radio Room: Roehrenradio mit Spitzbogen
        p.poly([(10, 50), (10, 24), (14, 13), (22, 7), (34, 7), (42, 13), (46, 24), (46, 50)], WALNUT)
        p.fpoly([(38, 49), (38, 14), (42, 18), (45, 26), (45, 49)], WALNUT_D)
        p.poly([(16, 34), (16, 24), (19, 16), (25, 12), (31, 12), (37, 16), (40, 24), (40, 34)], CREAM)
        for x in (22, 28, 34):
            p.line([(x, 15), (x, 33)], (150, 120, 90, 255), 1.6)
        p.ell(16, 38, 24, 46, BRASS, 1.8)
        p.ell(32, 38, 40, 46, BRASS, 1.8)
    elif name == "fireplace":                # Fireplace Room: Kamin mit Feuer
        p.rect(5, 10, 51, 17, WALNUT, 2)
        p.rect(9, 17, 47, 51, STONE)
        p.flat(40, 19, 45.5, 49.5, STONE_D)
        p.poly([(16, 51), (16, 32), (20, 26), (36, 26), (40, 32), (40, 51)], DARK)
        p.poly([(17, 51), (19, 38), (23, 43), (28, 28), (33, 42), (37, 36), (39, 51)], ORANGE, 1.8)
        p.poly([(22, 51), (24, 44), (28, 36), (32, 44), (34, 51)], FLAME, 1.4)
    elif name == "kitchen":                  # Kitchen: Kupfertopf mit Dampf
        p.ell(12, 4, 24, 14, (236, 236, 236, 255), 1.8)
        p.ell(24, 1, 38, 13, (236, 236, 236, 255), 1.8)
        p.rect(4, 24, 52, 29, (190, 104, 60, 255), 2.5)
        p.poly([(9, 29), (47, 29), (44, 50), (12, 50)], (204, 112, 64, 255))
        p.fpoly([(36, 30), (46, 30), (43.5, 49), (34, 49)], (160, 80, 44, 255))
        p.ell(24, 18, 32, 25, DARK, 1.8)
        p.rect(1, 31, 9, 36, (160, 80, 44, 255), 2, 1.6)
        p.rect(47, 31, 55, 36, (160, 80, 44, 255), 2, 1.6)
    elif name == "observatory":              # Observatory: Fernrohr auf Dreibein mit Stern
        p.line([(28, 32), (17, 53)], INK, 3.4)
        p.line([(28, 32), (39, 53)], INK, 3.4)
        p.line([(28, 32), (28, 53)], INK, 3.4)
        p.poly([(8, 37), (40, 14), (45, 21), (13, 44)], BRASS)
        p.fpoly([(11, 41), (43, 18.5), (44.2, 20.4), (12.6, 43.2)], BRASS_D)
        p.poly([(38, 11), (46, 5), (52, 15), (45, 22)], BRASS_D)
        p.ell(25, 27, 31, 33, DARK, 1.6)
        s = [(12 + 7 * math.cos(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.45),
              12 + 7 * math.sin(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else 0.45)) for i in range(10)]
        p.poly(s, FLAME, 1.4)
    elif name == "booth":                    # Director's Booth: Filmklappe
        p.rect(7, 22, 49, 51, DARK, 2)
        p.flat(9, 30, 47, 31.5, (90, 84, 92, 255))
        p.flat(9, 38, 47, 39.5, (90, 84, 92, 255))
        top = [(6, 22), (48, 10), (50, 17), (8, 29)]
        p.poly(top, (240, 238, 232, 255))
        for i in range(4):
            x0 = 10 + i * 10
            p.fpoly([(x0, 21.5 - i * 2.9 + 0.4), (x0 + 5, 20 - i * 2.9 + 0.4), (x0 + 7, 26.8 - i * 2.9), (x0 + 2, 28.3 - i * 2.9)], DARK)
        p.poly(top, None)
        p.ell(5, 19, 11, 25, BRASS, 1.6)
    elif name == "trophy":                   # Trophy Room: Pokal
        p.poly([(12, 8), (44, 8), (42, 22), (34, 30), (22, 30), (14, 22)], BRASS)
        p.fpoly([(36, 9.5), (42.5, 9.5), (40.6, 21.4), (33.5, 28.6)], BRASS_D)
        p.arc(5, 9, 21, 25, 90, 270, INK, 3.6)
        p.arc(35, 9, 51, 25, 270, 90, INK, 3.6)
        p.rect(25, 30, 31, 40, BRASS_D, 0, 2)
        p.rect(17, 40, 39, 45, BRASS)
        p.rect(13, 45, 43, 52, WALNUT, 1.5)
    elif name == "crypt":                    # Family Crypt: Mausoleum mit Kreuz
        p.rect(26, 3, 30, 15, STONE_D, 0, 1.8)
        p.rect(21, 6, 35, 10, STONE_D, 0, 1.8)
        p.poly([(5, 26), (28, 13), (51, 26)], STONE)
        p.rect(8, 26, 48, 52, STONE)
        p.flat(42, 28, 46.5, 50.5, STONE_D)
        p.rect(11, 26, 15, 52, (178, 174, 168, 255), 0, 1.8)
        p.rect(41, 26, 45, 52, (178, 174, 168, 255), 0, 1.8)
        p.poly([(20, 52), (20, 37), (24, 32), (32, 32), (36, 37), (36, 52)], DARK)
        p.line([(28, 34), (28, 51)], (90, 84, 92, 255), 1.4)
    elif name == "camp":                     # Crew Camp: Zelt
        p.poly([(3, 50), (28, 9), (53, 50)], (214, 120, 52, 255))
        p.fpoly([(28, 11), (51, 48.6), (40, 48.6)], (170, 86, 34, 255))
        p.poly([(18, 50), (28, 28), (38, 50)], DARK)
        p.line([(28, 9), (28, 4)], INK, 2.4)
        p.poly([(28, 4), (37, 6.5), (28, 9)], (236, 206, 90, 255), 1.4)
        p.line([(3, 50), (53, 50)], INK, 3)
    elif name == "chapel":                   # Chapel: Spitzbogenfenster mit Buntglas
        outer = [(10, 53), (10, 22), (14, 11), (28, 2), (42, 11), (46, 22), (46, 53)]
        p.poly(outer, STONE)
        inner = [(16, 49), (16, 23), (19, 15), (28, 8), (37, 15), (40, 23), (40, 49)]
        p.poly(inner, (64, 120, 170, 255))
        p.fpoly([(28, 9), (37, 15), (40, 23), (40, 32), (28, 32)], (200, 70, 56, 255))
        p.fpoly([(16, 32), (28, 32), (28, 49), (16, 49)], (220, 176, 60, 255))
        p.fpoly([(28, 32), (40, 32), (40, 49), (28, 49)], (82, 150, 90, 255))
        p.poly(inner, None)
        p.line([(28, 8), (28, 49)], INK, 2.2)
        p.line([(16, 32), (40, 32)], INK, 2.2)
    elif name == "laundry":                  # Laundry: Waschzuber mit Waschbrett und Schaum
        p.rect(30, 6, 46, 40, (176, 132, 84, 255), 2, 2)
        for y in range(12, 34, 5):
            p.line([(33, y), (43, y)], (120, 86, 54, 255), 1.6)
        p.poly([(5, 30), (51, 30), (46, 52), (10, 52)], (150, 156, 166, 255))
        p.fpoly([(40, 31), (50, 31), (45.4, 50.6), (36, 50.6)], (112, 118, 130, 255))
        p.rect(3, 27, 53, 32, (176, 182, 192, 255), 2)
        for x, y, r in ((12, 24, 5), (20, 21, 6), (28, 24, 5)):
            p.ell(x - r, y - r, x + r, y + r, (245, 248, 252, 255), 1.6)
    elif name == "terrace":                  # Terrace: Steinbalustrade mit Laterne
        p.rect(4, 26, 52, 32, STONE)
        p.rect(4, 47, 52, 53, STONE)
        for x in (10, 22, 34, 46):
            p.poly([(x - 3, 47), (x - 4, 42), (x - 2, 37), (x - 3, 32), (x + 3, 32), (x + 2, 37), (x + 4, 42), (x + 3, 47)], (178, 174, 168, 255), 1.8)
        p.line([(28, 26), (28, 18)], INK, 2.2)
        p.rect(22, 6, 34, 18, (60, 52, 48, 255), 2, 2)
        p.flat(24.5, 8.5, 31.5, 15.5, FLAME, 1)
        p.poly([(20, 7), (28, 1), (36, 7)], (60, 52, 48, 255), 1.8)
    elif name == "graveyard":                # Graveyard: Grabstein mit Kreuz im Gras
        p.poly([(12, 50), (12, 20), (15, 11), (22, 6), (34, 6), (41, 11), (44, 20), (44, 50)], STONE)
        p.fpoly([(37, 9), (41.5, 12), (42.5, 20), (42.5, 49), (37, 49)], STONE_D)
        p.rect(25.5, 15, 30.5, 38, (178, 174, 168, 255), 0, 1.8)
        p.rect(20, 20, 36, 25, (178, 174, 168, 255), 0, 1.8)
        p.poly([(3, 53), (6, 46), (10, 49), (16, 44), (22, 48), (28, 45), (34, 48), (40, 44), (46, 49), (50, 46), (53, 53)], (92, 128, 64, 255), 1.8)
    return p.done()


ICONS = {"Comms": "radio", "LifeSupp": "fireplace", "LowerEngine": "kitchen", "Nav": "observatory", "Security": "booth",
         "Weapons": "trophy", "Shields": "crypt", "UpperEngine": "camp", "Shields_small": "chapel", "UpperEngine_small": "laundry",
         # grosse Villa: Atlas verlegt die DivertPower-Ziele LifeSupp und UpperEngine in ihren echten Raum (Terrace, Graveyard)
         "Balcony": "terrace", "Laboratory": "graveyard"}


def patchboard():
    save("patchboard", "board", board(), False)
    for part in ("jack", "plug", "card", "lever", "plate"):
        save("patchboard", part, winter(f"patchboard_{part}"), False)
    for sys_name, motif in ICONS.items():
        save("patchboard", f"icon_{sys_name}", icon(motif), False)


ALL = {"tapedeck": tapedeck, "sack": sack, "bulbs": bulbs, "signature": signature, "wallsafe": wallsafe,
       "moodlight": moodlight, "boilers": boilers, "patchboard": patchboard}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "blick"]
    for name in (args or ALL):
        ALL[name]()
    if "blick" in sys.argv[1:]:
        for kind, files in made.items():
            S.blick(os.path.join(ROH, f"blick_{kind}.png"), files)
            print(f"blick_{kind}.png")
