# bau_bilder.py - Minispiel-Bilder Hollowmere Manor (Halloween), Gruppe C: recipe, handpump, funnel, measure, snap, stickroast,
# pullstart, orders, matchlight und das Kleid des Scans (warmup).
#
#   python bau_bilder.py          alle Bilder bauen: Rohbilder (TOR Mod/_rework/winter/roh/HC/*.png, erzeugt mit gen_all.sh aus
#                                 den Prompts hier) zerlegen, Teile mit genauer Form selbst zeichnen und alles als
#                                 Resources/villa/task_hm_<art>_<teil>.png ablegen, in der Groesse des Winter-Gegenstuecks
#                                 (task_wm_*, 100 px je Einheit, gleicher Anker), damit die Trefferflaechen der Bausteine passen.
#   python bau_bilder.py blick    danach Kontaktblaetter (roh/HC/kontakt_hc.png, kontakt_hc_szenen.png)
#
# Quellen je Teil (TARGETS unten):
#   cut:<name>    Zuschnitt aus einem H3-Blatt (sheet_c1, sheet_c2) bzw. dem breiten Rohbild ward_front, eingepasst
#   scene:<roh>   Szenenbild aus einem H3-Rohbild (zugeschnitten, ruhiger, Vignette, runder Rahmen)
#   wm:<teil>     Winter-Teil ohne Wintermotiv (Cold Case, nur gelesen), in die Farbwelt der Karte gezogen (waermer, dunkler)
#   wmraw:<teil>  Winter-Teil unveraendert (Fuellbilder und Glanz, die im Code getoent werden)
#   gl:<teil>     Glacier-Teil (Stockbrot), unveraendert
#   villa:<datei> vorhandenes Halloween-Bild der Karte (nur gelesen), eingepasst
#   draw:<name>   hier gezeichnet
# Steht hinter einer Quelle "|<ersatz>", gilt der Ersatz, solange das Rohbild fehlt (damit der Baustein nie eine graue Flaeche
# zeigt, auch wenn H3 noch nicht gelaufen ist).

import colorsys
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TOR = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ROH = os.path.join(TOR, "_rework", "winter", "roh", "HC")
CUT = os.path.join(ROH, "cut")
WM = os.path.join(TOR, "UnknownsColdCase", "Resources", "wmanor")
GL = os.path.join(TOR, "UnknownsColdCase", "Resources", "maps", "glacier")
OUT = os.path.join(TOR, "UnknownsHalloween", "Resources", "villa")
sys.path.insert(0, os.path.join(TOR, "_rework", "winter", "tools"))
import schnitt as S  # noqa: E402

INK = (31, 24, 22, 255)
K = 4                                   # Ueberabtastung beim Zeichnen
SW, SH = 644, 400                       # Szenenbild im Tafelrahmen (6,44 x 4,0 Einheiten)

SHEETS = [
    ("sheet_c1.png", 4, 2, "ing_red,ing_syrup,ing_choc,head_open,head_shut,rose,flytrap,vine"),
    ("sheet_c2.png", 3, 2, "candycorn,batcookie,pumpkin,skull,leaves,herbs"),
]

# Szenen: Rohbild -> (Zielteil, Anteil der Hoehe, der unten bleibt (1 = Unterkante), Helligkeit)
SCENES = {
    "scene_lab": ("recipe_scene", 1.0, 0.62),
    "scene_yard": ("handpump_scene", 1.0, 0.66),
    "scene_conservatory": ("measure_scene", 1.0, 0.70),
    "scene_camp": ("stickroast_scene", 1.0, 0.70),
    "scene_catering": ("orders_scene", 0.55, 0.88),
    "scene_ritual": ("matchlight_scene", 1.0, 0.80),
}

# (Teil, Quelle, Breite, Hoehe, Anker); Breite/Hoehe None = Masse des Winter-Gegenstuecks
TARGETS = [
    # recipe: Kunstblut in der Maskenwerkstatt
    ("recipe_pot", "wm:recipe_pot", None, None, None),
    ("recipe_fill", "wmraw:recipe_fill", None, None, None),
    ("recipe_gloss", "wmraw:recipe_gloss", None, None, None),
    ("recipe_trivet", "wm:recipe_trivet", None, None, None),
    ("recipe_ladle", "wm:recipe_ladle", None, None, None),
    ("recipe_spoon", "wm:recipe_spoon", None, None, None),
    ("recipe_card", "draw:card", 155, 270, None),
    ("recipe_ing0", "cut:ing_red|wm:recipe_ing0", 55, 115, "unten"),
    ("recipe_ing1", "cut:ing_syrup|wm:recipe_ing1", 55, 115, "unten"),
    ("recipe_ing2", "cut:ing_choc|wm:recipe_ing2", 55, 115, "unten"),
    # handpump / funnel: Hof hinter dem Set
    ("handpump_pump", "draw:pump", 130, 200, None),
    ("handpump_handle", "wm:handpump_handle", None, None, None),
    ("handpump_can", "wm:handpump_can", None, None, None),
    ("handpump_ice", "draw:web", 100, 45, None),
    ("funnel_can", "wm:funnel_can", None, None, None),
    ("funnel_generator", "draw:generator", 200, 155, None),
    ("funnel_funnel", "wm:funnel_funnel", None, None, None),
    # measure / snap: Wintergarten
    ("measure_tap", "wm:measure_tap", None, None, None),
    ("measure_can", "wm:measure_can", None, None, None),
    ("measure_pot", "wm:measure_pot", None, None, None),
    ("measure_window", "wmraw:measure_window", None, None, None),
    ("measure_wet", "wmraw:measure_wet", None, None, None),
    ("measure_plant0", "cut:rose|villa:plant_dry@top", 95, 135, "unten"),
    ("measure_plant1", "cut:flytrap|villa:feed_plant@top", 95, 135, "unten"),
    ("measure_plant2", "cut:vine|villa:plant_wet@top", 95, 135, "unten"),
    ("snap_stem", "wm:snap_stem", None, None, None),
    ("snap_head_open", "cut:head_open|villa:feed_fed", 160, 150, None),
    ("snap_head_shut", "cut:head_shut|villa:feed_hungry", 160, 110, None),
    ("snap_tongs", "wm:snap_tongs", None, None, None),
    ("snap_meat", "wm:snap_meat", None, None, None),
    ("snap_plate", "wm:snap_plate", None, None, None),
    # stickroast: Lagerfeuer im Crew Camp
    ("stickroast_fire", "villa:campfire", 200, 130, "unten"),
    ("stickroast_stick", "gl:stickroast_stick", None, None, None),
    ("stickroast_top", "gl:stickroast_top", None, None, None),
    ("stickroast_bottom", "gl:stickroast_bottom", None, None, None),
    ("stickroast_flame", "gl:stickroast_flame", None, None, None),
    # pullstart: Seilzug-Generator (neutral, waermer)
    ("pullstart_engine", "draw:engine", 220, 180, None),
    ("pullstart_grip", "wm:pullstart_grip", None, None, None),
    ("pullstart_choke", "wm:pullstart_choke", None, None, None),
    ("pullstart_gauge", "wm:pullstart_gauge", None, None, None),
    ("pullstart_lever", "wm:pullstart_lever", None, None, None),
    ("pullstart_dial", "wmraw:pullstart_dial", None, None, None),
    ("pullstart_needle", "wmraw:pullstart_needle", None, None, None),
    # orders: Catering-Tisch
    ("orders_dispenser", "wm:orders_dispenser", None, None, None),
    ("orders_lever", "wm:orders_lever", None, None, None),
    ("orders_cup", "wmraw:orders_cup", None, None, None),
    ("orders_fill", "wmraw:orders_fill", None, None, None),
    ("orders_top0", "wm:orders_top0", None, None, None),
    ("orders_top1", "cut:candycorn|wm:orders_top1", 52, 58, None),
    ("orders_top2", "cut:batcookie|villa:cookie", 52, 58, None),
    ("orders_slip", "draw:slip", 130, 230, None),
    ("orders_tray", "wm:orders_tray", None, None, None),
    # matchlight: Schutzkerzen hinter dem Salzkreis
    ("matchlight_wreath", "cut:ward_front|draw:ward", 430, 115, "unten"),
    ("matchlight_candle", "draw:candle", 80, 125, None),
    ("matchlight_box", "draw:matchbox", 140, 80, None),
    ("matchlight_match", "wm:matchlight_match", None, None, None),
    ("matchlight_flame", "wmraw:matchlight_flame", None, None, None),
    # warmup: Schminkspiegel (Szene als RGB wie im Winter, Staub und Spinnweben statt Eisblumen)
    ("warmup_frost", "draw:dust", 900, 640, None),
]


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


def defringe(im):
    """Halbdurchsichtige Randpixel mit Magenta-Schimmer auf die Konturfarbe ziehen."""
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if 0 < a < 250 and r > 120 and b > 120 and g < 110:
                px[x, y] = (INK[0], INK[1], INK[2], a)
    return im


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


def rehue(im, test, to):
    """Farbe umlegen: Pixel, fuer die test(h, s, v) gilt, bekommen Farbton und Saettigung von 'to' (RGB), die Helligkeit bleibt
    relativ (Schattenstufe und Glanz bleiben erhalten)."""
    im = im.convert("RGBA")
    px = im.load()
    th, ts, tv = colorsys.rgb_to_hsv(*(c / 255 for c in to))
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if not test(h, s, v):
                continue
            nv = min(1.0, v * tv / 0.8)
            nr, ng, nb = colorsys.hsv_to_rgb(th, ts * min(1.0, s / 0.7), nv)
            px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
    return im


def cobweb(d, corner, size, color=(226, 220, 210, 200), width=1.4, rings=4, spokes=5, wob=0.08, seed=1):
    """Spinnwebe in einer Ecke (corner = (x, y, dx, dy): Eckpunkt und Richtung ins Bild)."""
    x0, y0, dx, dy = corner
    rnd = random.Random(seed)
    angs = [math.pi / 2 * i / (spokes - 1) for i in range(spokes)]
    ends = [(x0 + dx * math.cos(a) * size, y0 + dy * math.sin(a) * size) for a in angs]
    for ex, ey in ends:
        d.line(kk(x0, y0, ex, ey), fill=color, width=max(1, int(width * K)))
    for r in range(1, rings + 1):
        rr = size * r / (rings + 0.6)
        pts = [(x0 + dx * math.cos(a) * rr, y0 + dy * math.sin(a) * rr) for a in angs]
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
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


def leaf(d, cx, cy, size, ang, col, seed=0):
    """Herbstblatt (gezackt, mit Mittelrippe), fuer Ecken und Kanten."""
    rnd = random.Random(seed)
    pts = []
    for i in range(14):
        t = i / 14 * 2 * math.pi
        r = size * (0.55 + 0.45 * abs(math.sin(t * 2.5))) * (1 if i % 2 == 0 else 0.78) * (0.9 + rnd.uniform(0, 0.15))
        rx, ry = r * math.cos(t) * 0.75, r * math.sin(t)
        ca, sa = math.cos(ang), math.sin(ang)
        pts.append(kk(cx + rx * ca - ry * sa, cy + rx * sa + ry * ca))
    d.polygon(pts, fill=col, outline=INK, width=max(1, int(1.6 * K)))
    ca, sa = math.cos(ang), math.sin(ang)
    d.line(kk(cx - size * 0.9 * -sa, cy - size * 0.9 * ca, cx + size * 0.8 * -sa, cy + size * 0.8 * ca),
           fill=(INK[0], INK[1], INK[2], 200), width=max(1, int(1.2 * K)))


def wm(name):
    return Image.open(os.path.join(WM, f"task_wm_{name}.png")).convert("RGBA")


# ------------------------------------------------------------------ recipe: Rezeptkarte der Maske

def draw_card():
    # gleiche Flaeche wie die Winterkarte (155 x 270, Papier 10..145 x 30..252), Klammer oben; statt Stechpalme ein
    # Kunstblut-Klecks mit zwei Laeufern an der Papierkante und ein Herbstblatt an der Klammer
    w, h = 155, 270
    im, d = canvas(w, h)
    d.rounded_rectangle(kk(3, 14, w - 3, h - 3), 10 * K, fill=(70, 42, 30, 255), outline=INK, width=4 * K)
    d.rounded_rectangle(kk(8, h - 22, w - 8, h - 8), 6 * K, fill=(54, 32, 22, 255))
    d.rectangle(kk(12, 30, w - 12, h - 16), fill=(238, 230, 208, 255), outline=INK, width=2 * K)
    d.rectangle(kk(w - 24, 32, w - 14, h - 18), fill=(222, 210, 184, 255))
    # Blut-Klecks oben rechts auf dem Papier, zwei Laeufer
    red, red_d = (150, 18, 24, 255), (112, 10, 18, 255)
    d.ellipse(kk(w - 52, 34, w - 20, 58), fill=red)
    for x, l in ((w - 44, 22), (w - 30, 12)):
        d.rounded_rectangle(kk(x - 3, 50, x + 3, 52 + l), 3 * K, fill=red)
        d.ellipse(kk(x - 4, 48 + l, x + 4, 56 + l), fill=red)
    d.ellipse(kk(w - 42, 38, w - 32, 46), fill=(196, 60, 60, 255))
    d.ellipse(kk(w - 60, 60, w - 54, 66), fill=red_d)
    # Klammer: Messing, Bogen mit Loch
    d.rounded_rectangle(kk(44, 4, 111, 34), 8 * K, fill=(186, 146, 70, 255), outline=INK, width=3 * K)
    d.rounded_rectangle(kk(50, 22, 105, 30), 4 * K, fill=(150, 112, 50, 255))
    d.ellipse(kk(71, 9, 84, 21), fill=(60, 40, 28, 255), outline=INK, width=2 * K)
    leaf(d, 30, 22, 13, -0.6, (214, 104, 34, 255), seed=2)
    leaf(d, 20, 32, 10, 0.5, (170, 58, 30, 255), seed=3)
    return down(im, w, h)


# ------------------------------------------------------------------ handpump / funnel / pullstart

def draw_pump():
    """Winter-Pumpe (Blau) als schwarzgruenes Gusseisen mit Rostflecken; Form bleibt (Auslauf und Schwengel-Ansatz)."""
    im = wm("handpump_pump")
    im = rehue(im, lambda h, s, v: 0.5 < h < 0.72 and s > 0.15, (54, 74, 58))
    rnd = random.Random(11)
    over, d = canvas(im.width, im.height)
    a = im.getchannel("A")
    for _ in range(26):
        x, y = rnd.uniform(20, im.width - 20), rnd.uniform(40, im.height - 20)
        if a.getpixel((int(x), int(y))) < 250:
            continue
        r = rnd.uniform(2.5, 6)
        d.ellipse(kk(x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(150, 78, 36, 170))
    over = down(over, im.width, im.height)
    keep = Image.new("RGBA", im.size, (0, 0, 0, 0))
    keep.paste(over, (0, 0), Image.composite(over.getchannel("A"), Image.new("L", im.size, 0), a))
    im.alpha_composite(keep)
    return im


def draw_web():
    """Spinnweben am Schwengel (statt Eis, 100 x 45): Faecher aus hellen Faeden mit dunkler Kante, eine Spinne."""
    w, h = 100, 45
    im, d = canvas(w, h)
    col = (236, 232, 222, 235)
    edge = (60, 50, 46, 150)
    for args in (((4, 4, 1, 1), 40, 4, 5, 5), ((w - 4, 4, -1, 1), 40, 4, 5, 6), ((w / 2, 2, 1, 1), 34, 3, 4, 7),
                 ((w / 2, 2, -1, 1), 34, 3, 4, 8)):
        corner, size, rings, spokes, seed = args
        cobweb(d, corner, size, color=edge, width=3.0, rings=rings, spokes=spokes, seed=seed)
        cobweb(d, corner, size, color=col, width=1.6, rings=rings, spokes=spokes, seed=seed)
    spider(d, 72, 30, 5, thread_from=(72, 4))
    return down(im, w, h)


def draw_generator():
    """Set-Generator (Winter: gruen) in Schwarz mit Warnorange; Form, Einfuellstutzen und Rad bleiben."""
    im = wm("funnel_generator")
    im = rehue(im, lambda h, s, v: 0.2 < h < 0.48 and s > 0.2, (210, 104, 30))
    return im


def draw_engine():
    """Seilzug-Motor (Winter: Rot) in Kuerbisorange, etwas dunkler."""
    im = wm("pullstart_engine")
    im = rehue(im, lambda h, s, v: (h < 0.06 or h > 0.93) and s > 0.35, (214, 100, 24))
    return autumn(im, warm=0.04, dark=0.04)


# ------------------------------------------------------------------ orders: Bestellzettel

def draw_slip():
    # Zettel wie im Winter (130 x 230, gezackte Unterkante, zwei Trennlinien), Papier leicht vergilbt, oben ein Kaffeefleck
    im = wm("orders_slip")
    im = rehue(im, lambda h, s, v: v > 0.8 and s < 0.25, (236, 226, 200))
    d = ImageDraw.Draw(im)
    d.arc((86, 14, 116, 40), 20, 320, fill=(150, 104, 62, 150), width=3)
    d.arc((90, 18, 112, 36), 200, 470, fill=(150, 104, 62, 90), width=2)
    return im


# ------------------------------------------------------------------ matchlight: Kerze, Schachtel, Salzkreis-Ersatz

def draw_candle():
    """Winter-Kerze (Rot, mit Wachslaeufern) als knochenweisse Kerze mit dunklen Wachslaeufern; Mulde oben bleibt."""
    im = wm("matchlight_candle")
    return rehue(im, lambda h, s, v: (h < 0.07 or h > 0.9) and s > 0.3, (232, 220, 190))


def draw_matchbox():
    # 140 x 80 wie im Winter: Reibflaeche oben (Zeilen 4..27, Trefferflaeche Strip = Box + (0 | 0,28)), schwarze Schachtel mit
    # kuerbisoranger Banderole, Etikett mit kleinem Kuerbis und Flamme (keine Schrift)
    w, h = 140, 80
    im, d = canvas(w, h)
    body = (6, 4, w - 6, h - 4)
    d.rounded_rectangle(kk(*body), 7 * K, fill=(46, 38, 42, 255))
    d.rectangle(kk(8, h - 16, w - 8, h - 6), fill=(30, 24, 28, 255))
    d.rectangle(kk(6, 30, w - 6, 35), fill=(222, 112, 30, 255))
    d.rounded_rectangle(kk(6, 4, w - 6, 27), 7 * K, fill=(104, 64, 40, 255))
    d.rectangle(kk(6, 16, w - 6, 27), fill=(104, 64, 40, 255))
    rnd = random.Random(3)
    for _ in range(420):
        x, y, r = rnd.uniform(9, w - 9), rnd.uniform(6, 25), rnd.uniform(0.4, 1.0)
        c = rnd.choice([(70, 42, 26, 255), (134, 88, 56, 255), (58, 34, 22, 255)])
        d.ellipse(kk(x - r, y - r, x + r, y + r), fill=c)
    d.line(kk(6, 27, w - 6, 27), fill=INK, width=3 * K)
    d.rounded_rectangle(kk(34, 39, 106, 69), 5 * K, fill=(238, 222, 184, 255), outline=INK, width=2 * K)
    d.ellipse(kk(58, 52, 82, 67), fill=(232, 116, 28, 255), outline=INK, width=2 * K)
    d.arc(kk(64, 52, 76, 67), 100, 260, fill=(180, 76, 16, 255), width=2 * K)
    d.arc(kk(64, 52, 76, 67), -80, 80, fill=(180, 76, 16, 255), width=2 * K)
    d.rectangle(kk(68, 48, 72, 53), fill=(70, 110, 40, 255), outline=INK, width=1 * K)
    fl = [(70, 40), (74, 45), (73, 48), (70, 49), (67, 48), (66, 45)]
    d.polygon([kk(*p) for p in fl], fill=(250, 196, 60, 255), outline=INK)
    d.rounded_rectangle(kk(*body), 7 * K, outline=INK, width=4 * K)
    return down(im, w, h)


def draw_ward():
    """Ersatz fuer den Salzkreis (430 x 115), solange das H3-Bild fehlt: dunkles Brett mit Salzlinie und Runen der Karte."""
    w, h = 430, 115
    im, d = canvas(w, h)
    d.rounded_rectangle(kk(6, 52, w - 6, h - 6), 10 * K, fill=(72, 46, 34, 255), outline=INK, width=4 * K)
    d.rounded_rectangle(kk(12, h - 26, w - 12, h - 12), 6 * K, fill=(56, 34, 24, 255))
    pts = [kk(14 + i * (w - 28) / 40, 50 - 5 * math.sin(i / 40 * math.pi) + random.Random(i).uniform(-1.5, 1.5))
           for i in range(41)]
    d.line(pts, fill=(240, 236, 226, 255), width=9 * K, joint="curve")
    # Kreidezeichen auf der Brettkante (Mondsichel und Punkte, keine Buchstaben), zwei kleine Kuerbisse, Herbstlaub
    chalk = (226, 218, 200, 255)
    for x in (110, 215, 320):
        d.ellipse(kk(x - 11, 70, x + 11, 92), fill=chalk)                 # gefuellte Sichel: Kreis, versetzt ausgeschnitten
        d.ellipse(kk(x - 5, 68, x + 15, 89), fill=(72, 46, 34, 255))
        for dx in (-22, 22):
            d.ellipse(kk(x + dx - 2.5, 79, x + dx + 2.5, 84), fill=chalk)
    for x, s in ((40, 1.0), (w - 44, 0.85)):
        for off, col in ((-9 * s, (204, 92, 22, 255)), (9 * s, (204, 92, 22, 255)), (0, (236, 120, 30, 255))):
            d.ellipse(kk(x + off - 12 * s, 66 - 22 * s, x + off + 12 * s, 66), fill=col, outline=INK, width=2 * K)
        d.rounded_rectangle(kk(x - 3 * s, 66 - 30 * s, x + 3 * s, 66 - 20 * s), 2 * K, fill=(80, 110, 40, 255), outline=INK,
                            width=1 * K)
    leaf(d, 74, 50, 13, -0.4, (214, 104, 34, 255), seed=4)
    leaf(d, w - 84, 50, 12, 0.5, (176, 62, 30, 255), seed=5)
    leaf(d, 270, 52, 10, 1.2, (150, 84, 36, 255), seed=6)
    return down(im, w, h)


# ------------------------------------------------------------------ warmup: Staub und Spinnweben auf dem Spiegel

def draw_dust():
    """900 x 640, wird ueber den Schirm gestreckt und mit dem Scan ausgeblendet: grauer Staubschleier mit Wischspuren und
    dichte Spinnweben in den Ecken."""
    w, h = 900, 640
    rnd = random.Random(21)
    dust = Image.new("L", (w // 4, h // 4), 0)
    dp = dust.load()
    for y in range(dust.height):
        for x in range(dust.width):
            dp[x, y] = int(60 + rnd.uniform(0, 70))
    dust = dust.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
    im = Image.new("RGBA", (w, h), (196, 188, 176, 0))
    im.putalpha(dust)
    d = ImageDraw.Draw(im)
    for _ in range(9):
        x, y = rnd.uniform(80, w - 80), rnd.uniform(60, h - 60)
        r = rnd.uniform(30, 70)
        d.ellipse((x - r, y - r * 0.5, x + r, y + r * 0.5), fill=(150, 140, 128, 120))
    im = im.filter(ImageFilter.GaussianBlur(3))
    web, wd = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0)), None
    wd = ImageDraw.Draw(web)
    global K
    keep, K = K, 2
    for corner, size, seed in (((6, 6, 1, 1), 240, 1), ((w - 6, 6, -1, 1), 200, 2), ((6, h - 6, 1, -1), 170, 3),
                               ((w - 6, h - 6, -1, -1), 230, 4)):
        cobweb(wd, corner, size, color=(70, 60, 56, 120), width=4.0, rings=6, spokes=7, seed=seed)
        cobweb(wd, corner, size, color=(240, 236, 228, 235), width=2.0, rings=6, spokes=7, seed=seed)
    spider(wd, w - 120, 210, 10, thread_from=(w - 120, 8))
    K = keep
    im.alpha_composite(web.resize((w, h), Image.LANCZOS))
    return im


# ------------------------------------------------------------------ Szenen

def rounded_mask(w, h, r):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def scene(raw, dst, keep, bright):
    src = os.path.join(ROH, raw + ".png")
    if not os.path.exists(src):
        print(f"FEHLT (Szene bleibt weg): {raw}")
        return None
    im = Image.open(src).convert("RGB")
    m = 10                                                  # Rand, den H3 manchmal hell malt
    im = im.crop((m, m, im.width - m, im.height - m))
    hh = round(im.width * SH / SW)
    y0 = round((im.height - hh) * keep)
    im = im.crop((0, y0, im.width, y0 + hh)).resize((SW, SH), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(0.8)
    im = ImageEnhance.Contrast(im).enhance(0.88)
    im = ImageEnhance.Brightness(im).enhance(bright)
    vig = Image.new("L", (SW, SH), 0)
    vp = vig.load()
    for y in range(SH):
        for x in range(SW):
            dx, dy = (x - SW / 2) / (SW / 2), (y - SH / 2) / (SH / 2)
            vp[x, y] = int(255 * min(1.0, 0.76 + 0.24 * (1 - min(1.0, dx * dx * 0.7 + dy * dy * 0.9))))
    im = Image.composite(im, Image.new("RGB", (SW, SH), (0, 0, 0)), vig)
    out = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    out.paste(im, (0, 0), rounded_mask(SW, SH, 18))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((1, 1, SW - 2, SH - 2), 18, outline=INK, width=5)
    d.rounded_rectangle((6, 6, SW - 7, SH - 7), 14, outline=(255, 220, 170, 40), width=1)
    return out


def warmup_scene():
    src = os.path.join(ROH, "warmup_scene.png")
    if not os.path.exists(src):
        print("FEHLT (Szene bleibt weg): warmup_scene")
        return None
    im = Image.open(src).convert("RGB").resize((936, 624), Image.LANCZOS)
    return ImageEnhance.Contrast(im).enhance(0.92)


# ------------------------------------------------------------------ Ablauf

def cut_sheets():
    for name, cols, rows, names in SHEETS:
        src = os.path.join(ROH, name)
        if not os.path.exists(src):
            print(f"FEHLT: {name}")
            continue
        S.blatt(src, cols, rows, CUT, names.split(","))
    wf = os.path.join(ROH, "ward_front.png")
    if os.path.exists(wf):
        os.makedirs(CUT, exist_ok=True)
        S.einzeln(wf, os.path.join(CUT, "ward_front.png"))


def source(spec, w, h, anchor):
    for alt in spec.split("|"):
        kind, _, name = alt.partition(":")
        if kind == "cut":
            p = os.path.join(CUT, name + ".png")
            if os.path.exists(p):
                im = defringe(clean_edge(Image.open(p).convert("RGBA")))
                return fit(im, w, h, anchor), alt
            continue
        if kind in ("wm", "wmraw"):
            im = wm(name)
            if (w, h) != (None, None) and im.size != (w, h):
                im = fit(im, w, h, anchor)
            return (autumn(im) if kind == "wm" else im), alt
        if kind == "gl":
            return Image.open(os.path.join(GL, f"task_glacier_{name}.png")).convert("RGBA"), alt
        if kind == "villa":
            fn, _, part = name.partition("@")
            im = Image.open(os.path.join(OUT, f"task_villa_{fn}.png")).convert("RGBA")
            if part == "top":                                   # nur die Pflanze ueber dem Topf
                im = trim(im)
                im = im.crop((0, 0, im.width, int(im.height * 0.58)))
            return fit(im, w, h, anchor), alt
        if kind == "draw":
            return globals()["draw_" + name](), alt
    raise RuntimeError(f"keine Quelle fuer {spec}")


def run():
    cut_sheets()
    os.makedirs(OUT, exist_ok=True)
    made = []
    for part, spec, w, h, anchor in TARGETS:
        if w is None:
            ref = os.path.join(WM, f"task_wm_{part}.png")
            if spec.startswith("gl:"):
                ref = os.path.join(GL, f"task_glacier_{part}.png")
            w, h = Image.open(ref).size
        im, used = source(spec, w, h, anchor)
        if im.size != (w, h):
            im = fit(im, w, h, anchor)
        p = os.path.join(OUT, f"task_hm_{part}.png")
        im.save(p, optimize=True)
        made.append(p)
        print(f"task_hm_{part}.png {w}x{h} <- {used}")
    for raw, (dst, keep, bright) in SCENES.items():
        im = scene(raw, dst, keep, bright)
        if im is not None:
            p = os.path.join(OUT, f"task_hm_{dst}.png")
            im.save(p, optimize=True)
            made.append(p)
            print(f"task_hm_{dst}.png {SW}x{SH} <- {raw}")
    im = warmup_scene()
    if im is not None:
        p = os.path.join(OUT, "task_hm_warmup_scene.png")
        im.save(p, optimize=True)
        made.append(p)
        print("task_hm_warmup_scene.png 936x624 <- warmup_scene")
    return made


def blick():
    import glob
    fs = sorted(glob.glob(os.path.join(OUT, "task_hm_*.png")))
    mine = tuple(f"task_hm_{k}_" for k in ("recipe", "handpump", "funnel", "measure", "snap", "stickroast", "pullstart",
                                           "orders", "matchlight", "warmup"))
    fs = [f for f in fs if os.path.basename(f).startswith(mine)]
    sc = [f for f in fs if f.endswith("_scene.png")]
    parts = [f for f in fs if f not in sc]
    S.blick(os.path.join(ROH, "kontakt_hc.png"), parts)
    if sc:
        S.blick(os.path.join(ROH, "kontakt_hc_szenen.png"), sc)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "blick":
        blick()
    else:
        run()
        blick()
