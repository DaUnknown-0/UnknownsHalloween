# bau_bilder.py - Minispiel-Bilder Hollowmere Manor (Halloween), Gruppe B: hearth, darksearch, seals, tuner, dome, scope,
# sweep, slidebox.
#
#   python bau_bilder.py          Rohbilder (TOR Mod/_rework/winter/roh/HB/*.png, erzeugt mit gen_all.sh aus den Prompts hier)
#                                 zerlegen, die Teile mit genauer Form selbst zeichnen und alles als
#                                 Resources/villa/task_hm_<art>_<teil>.png in der Groesse ablegen, die der Baustein erwartet
#                                 (100 px je Einheit, gleiche Masse und Anker wie das Winter-Gegenstueck task_wm_*).
#   python bau_bilder.py blick    danach ein Kontaktblatt aller fertigen Bilder (roh/HB/kontakt_hb.png)
#
# Quellen:
#   H3 (gen_all.sh): sheet1 (Skelett-Figur, Fledermaus, Drehbuchseite, Spinnweben, Ektoplasma, Geist, Hexe, Kerzenstumpf),
#                    sheet2 (Kamin, Raetselkiste, Antennenmast mit Kraehe, Siegelstein, Geister-Figur, Kaminrost),
#                    scene_circle (Beschwoerungskreis von oben), scene_shaft (Kaminschacht mit Vollmond).
#   Pillow (hier):   Streichholzschachtel und Reibflaeche, Sicherungskasten mit Sockeln an genau SocketPos, Kuppel mit freiem
#                    Spalt, Sternkarte, Spinnweben auf dem Radio, Fassungen und Ring im Beschwoerungskreis an genau den Plaetzen
#                    der Siegel.
#   Winter-Teile ohne Winter (Resources/wmanor von Cold Case, nur gelesen): Scheit, Korb, Streichholz, Blasebalg, Flamme,
#                    Sicherungen, Fach, Schalterplatte, Hebel, Radio, Drehknoepfe, Okularrand, Buerste, Asche, Russ, Riegel;
#                    leicht in die Farbwelt der Karte gezogen (waermer, etwas dunkler).

import math
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TOR = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ROH = os.path.join(TOR, "_rework", "winter", "roh", "HB")
CUT = os.path.join(ROH, "cut")
WM = os.path.join(TOR, "UnknownsColdCase", "Resources", "wmanor")
OUT = os.path.join(TOR, "UnknownsHalloween", "Resources", "villa")
SCHNITT = os.path.join(TOR, "_rework", "winter", "tools", "schnitt.py")

INK = (31, 24, 22, 255)
K = 4                                   # Ueberabtastung beim Zeichnen

SHEETS = [
    ("sheet1.png", 4, 2, "skeleton,bat,page,web,ecto,ghost,witch,candle"),
    ("sheet2.png", 3, 2, "fireplace,puzzlebox,antenna,seal,ghostfig,grate"),
]

# Ziel: (Teil, Quelle, Breite, Hoehe, Anker). Quelle "wm:<teil>" = Winter-Bild ohne Wintermotiv, angepasst;
# "cut:<name>" = Zuschnitt aus den H3-Blaettern (eingepasst); "draw:<name>" = hier gezeichnet (genau in Groesse).
TARGETS = [
    ("hearth_fireplace", "cut:fireplace", 360, 370, "unten"),
    ("hearth_grate", "draw:grate", 200, 98, None),
    ("hearth_log", "wm:hearth_log", 100, 66, None),
    ("hearth_basket", "wm:hearth_basket", 180, 120, None),
    ("hearth_matchbox", "draw:matchbox", 160, 80, None),
    ("hearth_strip", "draw:strip", 140, 30, None),
    ("hearth_match", "wm:hearth_match", 120, 20, None),
    ("hearth_bellows", "wm:hearth_bellows", 190, 85, None),
    ("hearth_flame", "wm:hearth_flame", 55, 80, None),
    ("darksearch_box", "draw:fusebox", 340, 290, None),
    ("darksearch_fuse", "wm:darksearch_fuse", 40, 80, None),
    ("darksearch_fuse_sooty", "wm:darksearch_fuse_sooty", 40, 80, None),
    ("darksearch_spare_tray", "wm:darksearch_spare_tray", 110, 35, None),
    ("darksearch_plate", "wm:darksearch_plate", 100, 190, None),
    ("darksearch_lever", "wm:darksearch_lever", 24, 85, None),
    ("darksearch_candle", "draw:candle", 34, 44, None),
    ("seals_circle", "draw:circle", 400, 400, None),
    ("seals_seal", "draw:seal", 64, 64, None),
    ("seals_ice", "draw:ecto", 74, 74, None),
    ("tuner_antenna", "cut:antenna", 100, 400, "mitte"),
    ("tuner_ice", "draw:web", 70, 60, None),
    ("tuner_radio", "draw:radio", 450, 370, None),
    ("tuner_knob", "wm:tuner_knob", 105, 105, None),
    ("dome_dome", "draw:dome", 500, 430, None),
    ("dome_card", "draw:card", 150, 195, None),
    ("scope_ring", "wm:scope_ring", 390, 390, None),
    ("scope_comet", "draw:ghost", 130, 55, None),
    ("scope_sleigh", "draw:witch", 110, 45, None),
    ("scope_knob", "wm:scope_knob", 140, 140, None),
    ("sweep_shaft", "draw:shaft", 370, 420, None),
    ("sweep_soot", "wm:sweep_soot", 340, 340, None),
    ("sweep_brush", "wm:sweep_brush", 120, 90, None),
    ("sweep_ash", "wm:sweep_ash", 240, 90, None),
    ("sweep_boot", "draw:bat", 75, 75, None),
    ("sweep_wishlist", "draw:page", 60, 75, None),
    ("slidebox_box", "draw:box", 420, 270, None),
    ("slidebox_lid", "draw:lid", 440, 55, None),
    ("slidebox_bolt", "wm:slidebox_bolt", 120, 38, None),
    ("slidebox_figure", "cut:ghostfig", 60, 100, "unten"),
]

# Sockelmitten wie MbDarkSearchMechanic.SocketPos (Kastenmitte, x -1,0 / 0 / 1,0, y +0,6 / -0,65), Bild 340 x 290 px
SOCKETS = [(70 + 100 * c, 85 if r == 0 else 210) for r in range(2) for c in range(3)]
# Plaetze der Siegel wie MbSealsMechanic.Spots (Einheiten um die Kreismitte), Bild 400 x 400 px
SEAL_SPOTS = [(0.0, 1.42), (0.95, 1.0), (0.95, -0.99), (-0.95, -0.99), (-0.95, 1.0)]


# ------------------------------------------------------------------ Grundlagen

def canvas(w, h):
    im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def kk(*v):
    return tuple(int(round(x * K)) for x in v)


def down(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def trim(im):
    box = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    return im.crop(box) if box else im


def fit(im, w, h, anchor):
    """Freigestelltes Motiv in w x h einpassen (Seitenverhaeltnis bleibt), Anker oben, mitte oder unten."""
    im = trim(im.convert("RGBA"))
    k = min(w / im.width, h / im.height)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = h - im.height if anchor == "unten" else 0 if anchor == "oben" else (h - im.height) // 2
    out.alpha_composite(im, ((w - im.width) // 2, y))
    return out


def clean_edge(im, peel=1):
    """Saum entfernen: Alpha um peel Pixel schrumpfen und harte Restpixel mit wenig Deckkraft loeschen."""
    a = im.getchannel("A")
    if peel > 0:
        a = a.filter(ImageFilter.MinFilter(peel * 2 + 1))
    a = a.point(lambda v: 0 if v < 40 else v)
    out = im.copy()
    out.putalpha(a)
    return out


def autumn(im, warm=0.10, dark=0.06):
    """Winter-Teil in die Farbwelt der Karte ziehen: etwas waermer (Kerzenlicht) und dunkler; Konturen bleiben."""
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            r2 = r * (1 - dark) + warm * 40
            g2 = g * (1 - dark) + warm * 12
            b2 = b * (1 - dark - warm * 0.9)
            px[x, y] = (min(255, int(r2)), min(255, int(g2)), max(0, int(b2)), a)
    return im


def cobweb(d, corner, size, color=(226, 220, 210, 200), width=1.4, rings=4, spokes=5, wob=0.08, seed=1):
    """Spinnwebe in einer Ecke (corner = (x, y, dx, dy): Eckpunkt und Richtung ins Bild), wie in der Tafel der Karte."""
    x0, y0, dx, dy = corner
    rnd = random.Random(seed)
    angs = [math.pi / 2 * i / (spokes - 1) for i in range(spokes)]
    ends = [(x0 + dx * math.cos(a) * size, y0 + dy * math.sin(a) * size) for a in angs]
    for ex, ey in ends:
        d.line(kk(x0, y0, ex, ey), fill=color, width=max(1, int(width * K)))
    for r in range(1, rings + 1):
        rr = size * r / (rings + 0.6)
        pts = []
        for i, a in enumerate(angs):
            pts.append((x0 + dx * math.cos(a) * rr, y0 + dy * math.sin(a) * rr))
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            # leicht durchhaengend zur Ecke hin
            mx, my = (ax + bx) / 2, (ay + by) / 2
            sag = 1 - wob * (1 + rnd.uniform(-0.3, 0.3))
            mx, my = x0 + (mx - x0) * sag, y0 + (my - y0) * sag
            d.line([kk(ax, ay), kk(mx, my), kk(bx, by)], fill=color, width=max(1, int(width * K)), joint="curve")


def spider(d, x, y, r, thread_from=None):
    """Kleine schwarze Spinne (Koerper, Kopf, acht Beine), optional am Faden."""
    if thread_from is not None:
        d.line(kk(thread_from[0], thread_from[1], x, y - r), fill=(220, 214, 204, 220), width=K)
    for side in (-1, 1):
        for i in range(4):
            a = math.radians(-40 + i * 27)
            kx, ky = x + side * r * 1.5 * math.cos(a), y + r * 1.0 * math.sin(a) - r * 0.2
            fx, fy = kx + side * r * 0.7, ky + r * 0.9
            d.line([kk(x, y), kk(kx, ky), kk(fx, fy)], fill=INK, width=max(1, int(r * 0.32 * K)), joint="curve")
    d.ellipse(kk(x - r, y - r * 0.9, x + r, y + r * 1.1), fill=(24, 20, 22, 255), outline=INK, width=K)
    d.ellipse(kk(x - r * 0.55, y - r * 1.5, x + r * 0.55, y - r * 0.6), fill=(24, 20, 22, 255), outline=INK, width=K)
    d.ellipse(kk(x - r * 0.35, y - r * 0.5, x - r * 0.05, y - r * 0.1), fill=(200, 60, 30, 255))


# ------------------------------------------------------------------ hearth: Streichholzschachtel und Reibflaeche

def draw_matchbox():
    # wie im Winterkleid (offene Lade rechts, Etikett mit Flamme), aber schwarze Schachtel mit kuerbisoranger Banderole
    w, h = 160, 80
    im, d = canvas(w, h)
    d.rounded_rectangle(kk(98, 18, 154, 70), 5 * K, fill=(214, 186, 140, 255), outline=INK, width=3 * K)
    d.rectangle(kk(102, 22, 150, 30), fill=(190, 160, 116, 255))
    for i in range(6):
        y = 34 + i * 6
        d.line(kk(104, y, 146, y), fill=(240, 226, 196, 255), width=3 * K)
        d.ellipse(kk(141, y - 3, 148, y + 3), fill=(40, 34, 32, 255), outline=INK, width=1 * K)
    body = (6, 10, 110, 72)
    d.rounded_rectangle(kk(*body), 7 * K, fill=(46, 38, 42, 255))
    d.rectangle(kk(10, 60, 106, 68), fill=(30, 24, 28, 255))
    d.rectangle(kk(10, 14, 106, 19), fill=(222, 112, 30, 255))
    d.rounded_rectangle(kk(24, 23, 92, 56), 5 * K, fill=(238, 222, 184, 255), outline=INK, width=2 * K)
    # Etikett: kleiner Kuerbis mit Flamme darueber
    d.ellipse(kk(46, 38, 70, 54), fill=(232, 116, 28, 255), outline=INK, width=2 * K)
    d.arc(kk(52, 38, 64, 54), 100, 260, fill=(180, 76, 16, 255), width=2 * K)
    d.arc(kk(52, 38, 64, 54), -80, 80, fill=(180, 76, 16, 255), width=2 * K)
    d.rectangle(kk(56, 34, 60, 39), fill=(70, 110, 40, 255), outline=INK, width=1 * K)
    fl = [(58, 24), (62, 30), (61, 34), (58, 35), (55, 34), (54, 30)]
    d.polygon([kk(*p) for p in fl], fill=(250, 196, 60, 255), outline=INK)
    d.rounded_rectangle(kk(*body), 7 * K, outline=INK, width=4 * K)
    return down(im, w, h)


def draw_strip():
    # Reibflaeche 140 x 30 (genau die Fangzone im Baustein): dunkel, koernig, abgerundet
    w, h = 140, 30
    im, d = canvas(w, h)
    d.rounded_rectangle(kk(3, 3, w - 3, h - 3), 8 * K, fill=(92, 52, 36, 255))
    rnd = random.Random(5)
    for _ in range(360):
        x, y, r = rnd.uniform(8, w - 8), rnd.uniform(7, h - 7), rnd.uniform(0.4, 1.0)
        c = rnd.choice([(60, 34, 24, 255), (130, 80, 50, 255), (48, 28, 20, 255)])
        d.ellipse(kk(x - r, y - r, x + r, y + r), fill=c)
    d.rounded_rectangle(kk(3, 3, w - 3, h - 3), 8 * K, outline=INK, width=3 * K)
    return down(im, w, h)


# ------------------------------------------------------------------ darksearch: Sicherungskasten des Filmsets

def draw_fusebox():
    w, h = 340, 290
    im, d = canvas(w, h)
    wood, wood_d = (88, 50, 34, 255), (66, 36, 24, 255)
    d.rounded_rectangle(kk(4, 4, w - 4, h - 4), 16 * K, fill=wood, outline=INK, width=5 * K)
    d.rounded_rectangle(kk(10, h - 40, w - 10, h - 9), 10 * K, fill=wood_d)
    # Maserung im Rahmen
    for y in (12, h - 16):
        d.line(kk(30, y, w - 30, y), fill=(108, 64, 42, 255), width=2 * K)
    # Rueckwand: dunkler Schiefer, Schattenstufe unten, vier Messingnieten
    d.rounded_rectangle(kk(22, 20, w - 22, h - 22), 10 * K, fill=(58, 56, 64, 255), outline=INK, width=4 * K)
    d.rounded_rectangle(kk(26, h - 60, w - 26, h - 26), 8 * K, fill=(46, 44, 52, 255))
    for x, y in ((36, 34), (w - 36, 34), (36, h - 36), (w - 36, h - 36)):
        d.ellipse(kk(x - 5, y - 5, x + 5, y + 5), fill=(176, 140, 78, 255), outline=INK, width=2 * K)
    d.rounded_rectangle(kk(40, 143, w - 40, 152), 4 * K, fill=(38, 36, 44, 255))
    # Porzellansockel: weiss, Schattenstufe rechts, Messingklemmen oben und unten
    for x, y in SOCKETS:
        d.rounded_rectangle(kk(x - 27, y - 47, x + 27, y + 47), 10 * K, fill=(236, 230, 214, 255), outline=INK, width=3 * K)
        d.rounded_rectangle(kk(x + 10, y - 43, x + 24, y + 43), 7 * K, fill=(204, 196, 178, 255))
        d.rounded_rectangle(kk(x - 13, y - 38, x + 13, y + 38), 6 * K, fill=(36, 32, 34, 255))
        for cy in (y - 34, y + 34):
            d.rounded_rectangle(kk(x - 16, cy - 6, x + 16, cy + 6), 4 * K, fill=(192, 150, 66, 255), outline=INK, width=2 * K)
    # Spinnweben in den oberen Ecken des Rahmens, eine Spinne am Faden rechts
    cobweb(d, (8, 8, 1, 1), 58, seed=3)
    cobweb(d, (w - 8, 8, -1, 1), 40, rings=3, spokes=4, seed=4)
    spider(d, w - 30, 64, 5, thread_from=(w - 30, 10))
    return down(im, w, h)


# ------------------------------------------------------------------ tuner: Radio der Crew

def draw_radio():
    """Winter-Radio (ohne Wintermotiv, Fenster bleibt genau dort, wo der Baustein die Anzeige hinlegt), waermer, mit
    Spinnweben an den oberen Ecken und einer Spinne am Faden rechts am Gehaeuse."""
    base = autumn(Image.open(os.path.join(WM, "task_wm_tuner_radio.png")), warm=0.08, dark=0.08)
    w, h = base.size
    over, d = canvas(w, h)
    # Netze an der Innenkante des Gehaeuses (die aeusseren Ecken sind rund) und unten rechts in der Stoffbespannung
    cobweb(d, (44, 40, 1, 1), 62, color=(236, 230, 220, 230), width=1.8, seed=7)
    cobweb(d, (w - 44, 40, -1, 1), 48, color=(236, 230, 220, 230), width=1.8, rings=3, spokes=4, seed=8)
    cobweb(d, (w - 52, h - 30, -1, -1), 56, color=(236, 230, 220, 210), width=1.6, rings=3, seed=9)
    spider(d, 80, 262, 9, thread_from=(80, 214))
    over = down(over, w, h)
    # Netz nur auf dem Gehaeuse (Alpha des Radios), die Spinne darf ueberstehen
    a = base.getchannel("A")
    web = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    web.paste(over, (0, 0), Image.composite(over.getchannel("A"), Image.new("L", (w, h), 0), a))
    base.alpha_composite(web)
    return base


# ------------------------------------------------------------------ dome: Kuppel und Sternkarte

def draw_dome():
    # Kuppelwand mit Spalt: Spalt x 150..350, y 20..380 (passt zu SlitX/SlitHalf/SkyLo/SkyHi im Baustein), wie im Winterkleid;
    # hier dunkles Holz mit Kupferrippen, Spinnweben in den oberen Ecken, eine Spinne am Faden
    w, h = 500, 430
    im, d = canvas(w, h)
    wall, dark, rib = (70, 46, 40, 255), (52, 34, 30, 255), (176, 104, 56, 255)
    d.rounded_rectangle(kk(3, 3, w - 3, h - 3), 34 * K, fill=wall, outline=INK, width=5 * K)
    # Bretterfugen
    for x in range(30, 140, 22):
        d.line(kk(x, 12, x, h - 12), fill=(60, 40, 34, 255), width=2 * K)
    for x in range(372, 480, 22):
        d.line(kk(x, 12, x, h - 12), fill=(60, 40, 34, 255), width=2 * K)
    for side in (-1, 1):
        for k in range(1, 4):
            x0 = 250 + side * (100 + k * 34)
            pts = []
            for i in range(21):
                t = i / 20
                y = 8 + t * (h - 16)
                x = x0 + side * 18 * math.sin(t * math.pi)
                pts.append((x, y))
            d.line([kk(*p) for p in pts], fill=dark, width=7 * K)
            d.line([kk(x + side * 3, y) for x, y in pts], fill=rib, width=2 * K)
            for i in range(2, 20, 4):
                x, y = pts[i]
                d.ellipse(kk(x - 4, y - 4, x + 4, y + 4), fill=(196, 150, 80, 255), outline=INK, width=K)
    # Fensterbank unten, Laufschienen links und rechts des Spalts
    d.rectangle(kk(150, 380, 350, 412), fill=(96, 60, 38, 255), outline=INK, width=4 * K)
    d.line(kk(154, 388, 346, 388), fill=(124, 80, 50, 255), width=3 * K)
    for x in (138, 350):
        d.rectangle(kk(x, 14, x + 12, 384), fill=(150, 98, 50, 255), outline=INK, width=3 * K)
    # Spinnweben in den oberen Ecken der Kuppelwand, Spinne am Faden links
    cobweb(d, (26, 26, 1, 1), 90, seed=11)
    cobweb(d, (w - 26, 26, -1, 1), 70, rings=3, seed=12)
    spider(d, 74, 250, 7, thread_from=(74, 40))
    # Spalt freischneiden (durchsichtig) und dunkel umranden
    d.rectangle(kk(150, 20, 350, 380), fill=(0, 0, 0, 0))
    d.rectangle(kk(148, 18, 352, 382), outline=INK, width=4 * K)
    return down(im, w, h)


def draw_card():
    # Sternkarte: Pergament mit angesengtem Rand in dunklem Holzrahmen; die Sterne zeichnet der Baustein darauf
    w, h = 150, 195
    im, d = canvas(w, h)
    d.rounded_rectangle(kk(3, 3, w - 3, h - 3), 10 * K, fill=(84, 52, 34, 255), outline=INK, width=4 * K)
    d.rounded_rectangle(kk(10, 10, w - 10, h - 10), 6 * K, fill=(150, 104, 58, 255))
    paper = (238, 222, 186, 255)
    d.rounded_rectangle(kk(13, 13, w - 13, h - 13), 5 * K, fill=paper)
    rnd = random.Random(31)
    # angesengter Rand: braune Flecken nach innen auslaufend
    # Saum in drei Stufen: breit hellbraun, schmal dunkelbraun, ganz aussen fast schwarz; unregelmaessig
    for col, depth, rmin, rmax, cnt in (((214, 176, 120, 255), 7, 2.5, 4.5, 150), ((150, 98, 52, 255), 3.5, 1.8, 3.2, 170),
                                        ((70, 42, 26, 255), 1.0, 1.2, 2.4, 170)):
        for _ in range(cnt):
            side = rnd.randrange(4)
            u = rnd.uniform(14, (w if side < 2 else h) - 14)
            r = rnd.uniform(rmin, rmax)
            e = 13 + rnd.uniform(0, depth)
            x, y = [(u, e), (u, h - e), (e, u), (w - e, u)][side]
            d.ellipse(kk(x - r, y - r, x + r, y + r), fill=col)
    for _ in range(6):
        x, y, r = rnd.randint(28, w - 28), rnd.randint(28, h - 40), rnd.randint(3, 6)
        d.ellipse(kk(x - r, y - r, x + r, y + r), fill=(228, 208, 168, 255))
    # kleine Mondsichel oben rechts als Zierde (ausserhalb der Sternfigur)
    d.ellipse(kk(w - 40, 22, w - 26, 36), fill=(200, 150, 70, 255))
    d.ellipse(kk(w - 36, 20, w - 24, 33), fill=paper)
    return down(im, w, h)


# ------------------------------------------------------------------ scope: Hexe (selten)

def draw_witch():
    """Hexe auf dem Besen aus dem Blatt, dazu ein weicher Mondschein-Saum, damit die Silhouette vor dem Nachthimmel
    sichtbar bleibt."""
    src = os.path.join(CUT, "witch.png")
    w, h = 110, 45
    raw = clean_edge(Image.open(src).convert("RGBA")) if os.path.exists(src) else witch_shape()
    core = fit(raw, w - 8, h - 6, "mitte")
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    halo = Image.new("RGBA", core.size, (255, 214, 150, 0))
    halo.putalpha(core.getchannel("A").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.4)).point(lambda v: int(v * 0.85)))
    out.alpha_composite(halo, (4, 3))
    out.alpha_composite(core, (4, 3))
    return out


# ------------------------------------------------------------------ seals: Beschwoerungskreis

def draw_circle():
    """Szene von oben (H3) rund ausgeschnitten; darauf genau an den Siegelplaetzen dunkle Fassungen mit Bronzerand und
    glimmendem Saum."""
    src = os.path.join(ROH, "scene_circle.png")
    if not os.path.exists(src):
        return None
    n = 400
    im = Image.open(src).convert("RGBA").resize((n, n), Image.LANCZOS)
    mask = Image.new("L", (n * K, n * K), 0)
    ImageDraw.Draw(mask).ellipse([8, 8, n * K - 8, n * K - 8], fill=255)
    mask = mask.resize((n, n), Image.LANCZOS)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    over, d = canvas(n, n)
    c = n / 2
    pts = [(c + x * 100, c - y * 100) for x, y in SEAL_SPOTS]
    # Der Kreidekreis der Szene liegt schon auf dem Radius der Plaetze (etwa 140 px); darauf nur die Fassungen.
    # Fassungen: dunkle Mulde mit Bronzerand, in die der Siegelstein gelegt wird
    for x, y in pts:
        d.ellipse(kk(x - 37, y - 37, x + 37, y + 37), outline=(236, 128, 40, 255), width=2 * K)
        d.ellipse(kk(x - 35, y - 35, x + 35, y + 35), fill=(30, 22, 20, 255), outline=INK, width=3 * K)
        d.ellipse(kk(x - 32, y - 32, x + 32, y + 32), outline=(150, 98, 52, 255), width=2 * K)
    over = down(over, n, n)
    glow = over.copy().filter(ImageFilter.GaussianBlur(5))
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.5)))
    out.alpha_composite(glow)
    out.alpha_composite(over)
    ring, d2 = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)), None
    ImageDraw.Draw(ring).ellipse([8, 8, n * K - 8, n * K - 8], outline=INK, width=20)
    out.alpha_composite(ring.resize((n, n), Image.LANCZOS))
    out.putalpha(Image.composite(out.getchannel("A"), Image.new("L", (n, n), 0), mask))
    return out


# ------------------------------------------------------------------ sweep: Schacht

# Ersatz, solange die eigene H3-Szene fehlt: der Ziegelschacht aus dem Winter-Rohbild (roh/MB/scene_shaft.png, nur gelesen;
# die Ziegel sind themenneutral), in der Oeffnung (x 430..594, y 416..584) ein selbst gemalter Nachthimmel mit Vollmond und
# Fledermaus statt Winterhimmel und Schnee; der Schacht nachtdunkler, Russ und Spinnweben dazu.
MB_SHAFT = os.path.join(TOR, "_rework", "winter", "roh", "MB", "scene_shaft.png")
OPEN = (428, 414, 596, 586)


def night_shaft():
    if not os.path.exists(MB_SHAFT):
        return None
    im = Image.open(MB_SHAFT).convert("RGBA")
    n = im.width
    # nachtdunkler und kuehler, zur Oeffnung hin etwas Mondlicht
    px = im.load()
    cx, cy = (OPEN[0] + OPEN[2]) / 2, (OPEN[1] + OPEN[3]) / 2
    for y in range(n):
        for x in range(n):
            r, g, b, a = px[x, y]
            dist = math.hypot(x - cx, y - cy) / (n * 0.7)
            k = 0.62 + 0.25 * max(0.0, 1 - dist * 1.6)
            px[x, y] = (int(r * k * 0.92), int(g * k * 0.92), int(b * k * 1.02), a)
    d = ImageDraw.Draw(im)
    rnd = random.Random(17)
    for _ in range(26):                                                                                   # Russflecken
        x, y = rnd.uniform(60, n - 60), rnd.uniform(60, n - 60)
        if OPEN[0] - 40 < x < OPEN[2] + 40 and OPEN[1] - 40 < y < OPEN[3] + 40:
            continue
        r = rnd.uniform(18, 46)
        blot = Image.new("L", im.size, 0)
        ImageDraw.Draw(blot).ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=110)
        im.paste((16, 12, 12, 255), (0, 0), blot.filter(ImageFilter.GaussianBlur(10)))
    # Nachthimmel in der Oeffnung
    x0, y0, x1, y1 = OPEN
    sky = Image.new("RGBA", (x1 - x0, y1 - y0))
    sd = ImageDraw.Draw(sky)
    for yy in range(sky.height):
        t = yy / sky.height
        sd.line([0, yy, sky.width, yy], fill=(int(22 + 20 * t), int(28 + 22 * t), int(70 + 30 * t), 255))
    for _ in range(14):
        sx, sy = rnd.uniform(6, sky.width - 6), rnd.uniform(6, sky.height - 6)
        sd.ellipse([sx - 1.5, sy - 1.5, sx + 1.5, sy + 1.5], fill=(236, 236, 214, 255))
    mx, my, mr = 104, 62, 34
    glow = Image.new("RGBA", sky.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([mx - mr - 18, my - mr - 18, mx + mr + 18, my + mr + 18], fill=(255, 240, 190, 120))
    sky.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)))
    sd = ImageDraw.Draw(sky)
    sd.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(250, 240, 204, 255), outline=INK, width=3)
    sd.chord([mx - mr + 4, my - mr + 4, mx + mr - 2, my + mr - 2], 300, 120, fill=(230, 214, 166, 255))
    for ox, oy, rr in ((-10, -8, 7), (12, 10, 5), (-4, 16, 4)):                                         # Krater
        sd.ellipse([mx + ox - rr, my + oy - rr, mx + ox + rr, my + oy + rr], fill=(222, 206, 160, 255))
    # Fledermaus vor dem Mond
    bx, by = 92, 70
    wing = [(bx, by), (bx - 26, by - 12), (bx - 20, by - 2), (bx - 26, by + 4), (bx - 12, by + 2), (bx - 6, by + 8), (bx, by + 4),
            (bx + 6, by + 8), (bx + 12, by + 2), (bx + 26, by + 4), (bx + 20, by - 2), (bx + 26, by - 12)]
    sd.polygon(wing, fill=(18, 14, 18, 255))
    sd.ellipse([bx - 5, by - 6, bx + 5, by + 6], fill=(18, 14, 18, 255))
    sd.polygon([(bx - 4, by - 4), (bx - 5, by - 10), (bx - 1, by - 5)], fill=(18, 14, 18, 255))
    sd.polygon([(bx + 4, by - 4), (bx + 5, by - 10), (bx + 1, by - 5)], fill=(18, 14, 18, 255))
    im.alpha_composite(sky, (x0, y0))
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=5)
    # Spinnweben in den Ecken der Ziegel
    over, od = canvas(n // 4, n // 4)
    cobweb(od, (2, 2, 1, 1), 60, color=(214, 208, 200, 200), width=1.2, seed=31)
    cobweb(od, (n // 4 - 2, 2, -1, 1), 46, color=(214, 208, 200, 200), width=1.2, rings=3, seed=32)
    cobweb(od, (2, n // 4 - 2, 1, -1), 40, color=(214, 208, 200, 190), width=1.2, rings=3, spokes=4, seed=33)
    im.alpha_composite(over.resize((n, n), Image.LANCZOS))
    return im



def draw_shaft():
    src = os.path.join(ROH, "scene_shaft.png")
    w, h = 370, 420
    im = Image.open(src).convert("RGBA") if os.path.exists(src) else night_shaft()
    if im is None:
        return None
    k = w / h
    if im.width / im.height > k:
        nw = int(im.height * k)
        im = im.crop(((im.width - nw) // 2, 0, (im.width - nw) // 2 + nw, im.height))
    im = im.resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle([1, 1, w - 2, h - 2], radius=26, outline=INK, width=5)
    return out


# ------------------------------------------------------------------ slidebox: Kiste und Deckel

def nine(im, w, h, cw, ch):
    """Auf w x h bringen, ohne die Ecken zu verzerren: Ecken (cw x ch in der Quelle) gleichmaessig skaliert, Raender
    und Mitte gedehnt."""
    sw, sh = im.size
    k = min(h * 0.3 / ch, w * 0.3 / cw)                     # Ecken im Ziel hoechstens 30 % der Kante
    tw, th = round(cw * k), round(ch * k)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    xs = [(0, cw, 0, tw), (cw, sw - cw, tw, w - tw), (sw - cw, sw, w - tw, w)]
    ys = [(0, ch, 0, th), (ch, sh - ch, th, h - th), (sh - ch, sh, h - th, h)]
    for x0, x1, X0, X1 in xs:
        for y0, y1, Y0, Y1 in ys:
            part = im.crop((x0, y0, x1, y1)).resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
            out.alpha_composite(part, (X0, Y0))
    return out


def box_src():
    src = os.path.join(CUT, "puzzlebox.png")
    if not os.path.exists(src):
        return None
    return clean_edge(trim(Image.open(src).convert("RGBA")))


def draw_box():
    # die Kiste aus dem Blatt ist fast quadratisch; auf die volle Flaeche (die Riegel brauchen die Vorderseite) mit festen
    # Ecken gedehnt, damit Messingkappen und Schnitzereien nicht platt werden
    im = box_src()
    if im is None:
        return None
    c = round(min(im.size) * 0.24)
    return nine(im, 420, 270, c, c)


def draw_grate():
    """Kaminrost: im Blatt rechts angeschnitten, daher die linke Haelfte gespiegelt zu einem ganzen, symmetrischen Rost."""
    src = os.path.join(CUT, "grate.png")
    if not os.path.exists(src):
        return None
    im = clean_edge(trim(Image.open(src).convert("RGBA")))
    half = im.crop((0, 0, im.width // 2, im.height))
    full = Image.new("RGBA", (half.width * 2, im.height), (0, 0, 0, 0))
    full.alpha_composite(half, (0, 0))
    full.alpha_composite(half.transpose(Image.FLIP_LEFT_RIGHT), (half.width, 0))
    return fit(full, 200, 98, "unten")


def draw_lid():
    """Deckel: oberer Rand der gedehnten Kiste (Holz, Schnitzerei, Messingkappen) als flacher Streifen, unten dunkel
    abgeschlossen."""
    im = box_src()
    if im is None:
        return None
    c = round(min(im.size) * 0.24)
    box = nine(im, 440, 283, c, c)
    lid = box.crop((0, 0, 440, 55)).copy()
    d = ImageDraw.Draw(lid)
    d.rectangle([2, 48, 437, 54], fill=INK)
    return lid


# ------------------------------------------------------------------ Ersatz fuer sheet1 (Pillow): wird genommen, solange
# das H3-Blatt fehlt (zweimal am Speicher gescheitert); liegt der Zuschnitt vor, gewinnt er

def from_cut(name, w, h, anchor):
    p = os.path.join(CUT, name + ".png")
    return fit(clean_edge(Image.open(p).convert("RGBA")), w, h, anchor) if os.path.exists(p) else None


def draw_candle():
    # Kerzenstumpf 34 x 44, Oberkante = Dochtspitze (der Baustein haengt das Bild mit Pivot oben unter die Flamme)
    w, h = 34, 44
    im, d = canvas(w, h)
    wax, wax_d, wax_l = (238, 226, 196, 255), (206, 190, 154, 255), (252, 246, 228, 255)
    d.rounded_rectangle(kk(3, 34, 31, 42), 3 * K, fill=(46, 40, 40, 255), outline=INK, width=2 * K)       # Eisenschale
    d.rectangle(kk(5, 35, 29, 37), fill=(78, 70, 68, 255))
    d.rectangle(kk(9, 8, 25, 36), fill=wax)
    d.rectangle(kk(19, 8, 25, 36), fill=wax_d)
    d.rectangle(kk(11, 11, 13, 33), fill=wax_l)
    d.line(kk(9, 8, 9, 36), fill=INK, width=2 * K)
    d.line(kk(25, 8, 25, 36), fill=INK, width=2 * K)
    for cx, ln in ((12, 9), (21, 15)):                                                                  # Wachslaeufer
        d.rounded_rectangle(kk(cx - 2, 7, cx + 2, 7 + ln), 2 * K, fill=wax, outline=INK, width=1 * K)
    d.ellipse(kk(8, 4, 26, 11), fill=wax_l, outline=INK, width=2 * K)
    d.ellipse(kk(12, 6, 22, 9), fill=wax_d)
    d.line(kk(17, 0.5, 17, 7), fill=INK, width=2 * K)                                                   # Docht
    return down(im, w, h)


def draw_ecto():
    """Ektoplasma-Klecks von oben (74 x 74): gruen, durchscheinend, Tropfenrand, eine Schattenstufe, Glanz und Blasen."""
    got = from_cut("ecto", 74, 74, "mitte")
    if got is not None:
        return got
    w = h = 74
    im, d = canvas(w, h)
    rnd = random.Random(21)
    c = 37
    pts = []
    for i in range(36):
        a = i / 36 * math.tau
        r = 27 + 3.5 * math.sin(a * 5 + 0.7) + rnd.uniform(-1.5, 1.5)
        if i % 7 == 3:
            r += 6                                                                                          # Tropfen
        pts.append((c + math.cos(a) * r, c + math.sin(a) * r))
    d.polygon([kk(*p) for p in pts], fill=(96, 214, 84, 235))
    shade = [(c + (x - c) * 0.88 + 3, c + (y - c) * 0.88 + 4) for x, y in pts]
    d.polygon([kk(*p) for p in shade], fill=(64, 176, 62, 235))
    inner = [(c + (x - c) * 0.72 - 2, c + (y - c) * 0.72 - 2) for x, y in pts]
    d.polygon([kk(*p) for p in inner], fill=(128, 236, 104, 235))
    d.line([kk(*p) for p in pts + [pts[0]]], fill=(24, 60, 28, 255), width=3 * K, joint="curve")
    d.ellipse(kk(22, 20, 36, 28), fill=(214, 255, 196, 240))
    d.ellipse(kk(40, 18, 45, 23), fill=(214, 255, 196, 230))
    for x, y, r in ((46, 44, 4), (28, 47, 3), (51, 32, 2.5)):
        d.ellipse(kk(x - r, y - r, x + r, y + r), fill=(150, 244, 128, 240), outline=(40, 110, 44, 255), width=1 * K)
        d.ellipse(kk(x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2), fill=(230, 255, 220, 255))
    out = down(im, w, h)
    glow = out.filter(ImageFilter.GaussianBlur(3))
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.35)))
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base.alpha_composite(glow)
    base.alpha_composite(out)
    return base


def draw_web():
    """Spinnweben-Knaeuel am Mast (70 x 60): dichtes graues Gespinst, helle Faeden darueber, kleine Spinne."""
    got = from_cut("web", 70, 60, "mitte")
    if got is not None:
        return got
    w, h = 70, 60
    im, d = canvas(w, h)
    rnd = random.Random(13)
    cx, cy = 35, 31
    blob = []
    for i in range(28):
        a = i / 28 * math.tau
        rx, ry = 31 + rnd.uniform(-3, 2), 25 + rnd.uniform(-3, 2)
        blob.append((cx + math.cos(a) * rx, cy + math.sin(a) * ry))
    d.polygon([kk(*p) for p in blob], fill=(150, 146, 150, 215))
    d.polygon([kk(cx + (x - cx) * 0.8 + 2, cy + (y - cy) * 0.8 + 3) for x, y in blob], fill=(124, 120, 126, 215))
    for _ in range(26):                                                                                   # Faeden
        a0, a1 = rnd.uniform(0, math.tau), rnd.uniform(0, math.tau)
        p0 = (cx + math.cos(a0) * 28, cy + math.sin(a0) * 22)
        p1 = (cx + math.cos(a1) * 28, cy + math.sin(a1) * 22)
        m = ((p0[0] + p1[0]) / 2 + rnd.uniform(-6, 6), (p0[1] + p1[1]) / 2 + rnd.uniform(-6, 6))
        d.line([kk(*p0), kk(*m), kk(*p1)], fill=(236, 232, 228, 235), width=K, joint="curve")
    d.line([kk(*p) for p in blob + [blob[0]]], fill=INK, width=2 * K, joint="curve")
    for _ in range(7):                                                                                    # lose Enden
        a = rnd.uniform(0, math.tau)
        p0 = (cx + math.cos(a) * 29, cy + math.sin(a) * 23)
        p1 = (cx + math.cos(a) * 34, cy + math.sin(a) * 28)
        d.line([kk(*p0), kk(min(w - 1, max(1, p1[0])), min(h - 1, max(1, p1[1])))], fill=(226, 222, 218, 230), width=K)
    spider(d, 44, 26, 4.5)
    return down(im, w, h)


def draw_page():
    """Zerknuellte Drehbuchseite (60 x 75): Leerzeilen, Russflecken, angesengte Ecke oben rechts."""
    got = from_cut("page", 60, 75, "mitte")
    if got is not None:
        return got
    w, h = 60, 75
    im, d = canvas(w, h)
    outline = [(6, 6), (20, 4), (34, 7), (44, 5), (50, 14), (54, 26), (52, 40), (55, 54), (52, 68), (36, 71), (22, 69),
               (8, 71), (5, 56), (7, 40), (4, 24)]
    d.polygon([kk(*p) for p in outline], fill=(240, 228, 196, 255))
    d.polygon([kk(*p) for p in [(30, 6), (44, 5), (50, 14), (54, 26), (52, 40), (55, 54), (52, 68), (36, 71), (32, 40)]],
              fill=(218, 202, 164, 255))
    for i, y in enumerate(range(16, 66, 7)):                                                               # Leerzeilen
        x1 = 46 if i % 3 else 34
        d.line(kk(12, y, x1, y + (1 if i % 2 else -1)), fill=(150, 140, 128, 255), width=2 * K)
    d.line(kk(12, 10, 26, 10), fill=(110, 100, 92, 255), width=3 * K)                                      # Ueberschrift
    for x, y in ((18, 30), (40, 52)):                                                                      # Knicke
        d.line(kk(x - 8, y - 6, x + 8, y + 7), fill=(196, 180, 146, 255), width=K)
    d.ellipse(kk(14, 46, 24, 54), fill=(96, 86, 80, 160))
    burnt = [(36, 6), (44, 5), (50, 14), (54, 26), (46, 22), (40, 16)]
    d.polygon([kk(*p) for p in burnt], fill=(40, 30, 26, 255))
    d.line([kk(*p) for p in [(36, 6), (40, 16), (46, 22), (54, 26)]], fill=(230, 110, 30, 255), width=2 * K)
    d.line([kk(*p) for p in outline + [outline[0]]], fill=INK, width=3 * K, joint="curve")
    return down(im, w, h)


def draw_ghost():
    """Geist fuer das Fernrohr (130 x 55), wie ein Komet: Kopf rechts, langer wehender Schweif nach links, mintfarbener
    Schein. Das Ziel im Fadenkreuz ist die Bildmitte."""
    got = from_cut("ghost", 130, 55, "mitte")
    if got is not None:
        return got
    w, h = 130, 55
    im, d = canvas(w, h)
    top, bot = [], []
    for i in range(41):
        t = i / 40                                                                                         # 0 Schweif, 1 Kopf
        x = 6 + t * 98
        half = 3 + 15 * (t ** 1.4)
        wave = math.sin(t * 9) * 3 * (1 - t)
        top.append((x, 27 - half + wave))
        bot.append((x, 28 + half + wave + (2.5 * math.sin(t * 22) * (1 - t) if t < 0.85 else 0)))
    head_c, head_r = (104, 27), 20
    body = top + [(head_c[0] + head_r * math.cos(a), head_c[1] + head_r * math.sin(a))
                  for a in [math.radians(v) for v in range(-90, 91, 10)]] + bot[::-1]
    d.polygon([kk(*p) for p in body], fill=(246, 250, 244, 255))
    shade = [(x, y + 3) for x, y in bot[10:]] + [(head_c[0] + head_r * math.cos(a), head_c[1] + head_r * math.sin(a))
                                                 for a in [math.radians(v) for v in range(80, 0, -10)]]
    d.polygon([kk(*p) for p in [(x, y - 6) for x, y in bot[10:]] + shade[::-1]], fill=(196, 232, 214, 255))
    d.line([kk(*p) for p in body + [body[0]]], fill=(30, 40, 44, 255), width=3 * K, joint="curve")
    for ex in (100, 112):                                                                                  # Augen
        d.ellipse(kk(ex - 3, 19, ex + 3, 29), fill=(24, 28, 34, 255))
        d.ellipse(kk(ex - 1.5, 20.5, ex + 0.5, 23), fill=(255, 255, 255, 255))
    d.ellipse(kk(104, 31, 110, 37), fill=(24, 28, 34, 255))                                               # Mund
    out = down(im, w, h)
    glow = out.filter(ImageFilter.GaussianBlur(4))
    g = Image.new("RGBA", (w, h), (170, 255, 214, 0))
    g.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.6)))
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base.alpha_composite(g)
    base.alpha_composite(out)
    return base


def witch_shape():
    """Hexe auf dem Besen als schwarze Silhouette (fliegt nach rechts), fuer den seltenen Vorbeiflug im Fernrohr."""
    w, h = 220, 110
    im, d = canvas(w, h)
    blk = (20, 16, 20, 255)
    d.line(kk(26, 86, 214, 70), fill=blk, width=5 * K)                                                     # Stiel
    d.polygon([kk(*p) for p in [(48, 82), (14, 66), (4, 74), (2, 88), (10, 102), (50, 90)]], fill=blk)    # Reisig
    for y0 in (68, 76, 84, 92, 100):
        d.line(kk(0, y0 + 2, 44, 86), fill=blk, width=2 * K)
    # Umhang: weht nach hinten, Wellenkante
    cape = [(122, 78), (112, 50), (92, 46), (70, 52), (56, 46), (60, 58), (44, 60), (54, 70), (42, 76), (70, 74), (100, 82)]
    d.polygon([kk(*p) for p in cape], fill=blk)
    d.polygon([kk(*p) for p in [(102, 80), (128, 78), (132, 54), (118, 42), (102, 50)]], fill=blk)        # Rumpf
    d.line(kk(124, 56, 160, 68), fill=blk, width=5 * K)                                                    # Arm zum Stiel
    d.ellipse(kk(112, 26, 134, 48), fill=blk)                                                              # Kopf
    d.polygon([kk(*p) for p in [(132, 38), (142, 42), (132, 43)]], fill=blk)                               # Nase
    d.polygon([kk(*p) for p in [(96, 30), (150, 26), (146, 32), (100, 36)]], fill=blk)                    # Hutkrempe
    d.polygon([kk(*p) for p in [(108, 31), (136, 29), (124, 10), (112, 2), (98, 6), (110, 12)]], fill=blk)  # Hutspitze, geknickt
    d.polygon([kk(*p) for p in [(116, 78), (134, 94), (144, 92), (126, 76)]], fill=blk)                    # Bein
    d.polygon([kk(*p) for p in [(134, 92), (154, 94), (150, 88)]], fill=blk)                               # Stiefel
    return trim(down(im, w, h))


def draw_bat():
    """Fledermaus, die aus dem Schacht faellt (75 x 75): die Fledermaus der Karte (task_villa_bat, nur gelesen) kopfueber
    gedreht, dazu drei Schwindelsterne."""
    got = from_cut("bat", 75, 75, "mitte")
    if got is not None:
        return got
    bat = Image.open(os.path.join(OUT, "task_villa_bat.png")).convert("RGBA").rotate(160, resample=Image.BICUBIC, expand=True)
    out = fit(bat, 66, 62, "unten")
    full = Image.new("RGBA", (75, 75), (0, 0, 0, 0))
    full.alpha_composite(out, (5, 13))
    over, d = canvas(75, 75)
    for x, y, r in ((18, 10, 5), (38, 5, 4), (57, 11, 5)):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append(kk(x + math.cos(a) * rr, y + math.sin(a) * rr))
        d.polygon(pts, fill=(250, 210, 80, 255), outline=INK, width=K)
    full.alpha_composite(down(over, 75, 75))
    return full


def draw_seal():
    """Siegelstein: der Basaltstein aus dem Blatt ist fast schwarz und verschwindet in der Fassung; die Steinflaeche wird
    auf ein mittleres, warmes Grau gehoben (Bronzerand und Kontur bleiben), damit Stein und Rune lesbar sind."""
    im = from_cut("seal", 64, 64, "mitte")
    if im is None:
        return None
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            lum = (r * 3 + g * 6 + b) / 10
            if a and 25 < lum < 95 and abs(r - b) < 25:
                k = 2.1
                px[x, y] = (min(255, int(r * k + 8)), min(255, int(g * k + 2)), min(255, int(b * k - 4)), a)
    return im

DRAW = {
    "matchbox": draw_matchbox, "strip": draw_strip, "fusebox": draw_fusebox, "radio": draw_radio, "dome": draw_dome,
    "card": draw_card, "grate": draw_grate, "candle": draw_candle, "ecto": draw_ecto, "web": draw_web,
    "page": draw_page, "seal": draw_seal, "ghost": draw_ghost, "bat": draw_bat, "witch": draw_witch, "circle": draw_circle, "shaft": draw_shaft, "box": draw_box, "lid": draw_lid,
}


def run(*args):
    r = subprocess.run([sys.executable, SCHNITT, *args], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())


def main(only=None):
    os.makedirs(CUT, exist_ok=True)
    if only is None:
        for f, cols, rows, names in SHEETS:
            p = os.path.join(ROH, f)
            if os.path.exists(p):
                run("blatt", p, str(cols), str(rows), CUT, names)
            else:
                print(f"fehlt: {f}")
    for name, src, w, h, anchor in TARGETS:
        if only and not any(name.startswith(o) for o in only):
            continue
        kind, key = src.split(":", 1)
        dst = os.path.join(OUT, f"task_hm_{name}.png")
        if kind == "wm":
            im = autumn(Image.open(os.path.join(WM, f"task_wm_{key}.png")))
        elif kind == "draw":
            im = DRAW[key]()
        else:
            p = os.path.join(CUT, key + ".png")
            im = fit(clean_edge(Image.open(p).convert("RGBA")), w, h, anchor) if os.path.exists(p) else None
        if im is None:
            print(f"fehlt Quelle fuer task_hm_{name}.png ({src})")
            continue
        if im.size != (w, h):
            raise SystemExit(f"falsche Groesse {im.size} fuer {name}, erwartet {(w, h)}")
        im.save(dst)
        print(f"task_hm_{name}.png {w}x{h}")


def blick():
    files = [os.path.join(OUT, f"task_hm_{n}.png") for n, *_ in TARGETS]
    run("blick", os.path.join(ROH, "kontakt_hb.png"), *[f for f in files if os.path.exists(f)])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "blick":
        blick()
    else:
        main(sys.argv[1:] or None)
