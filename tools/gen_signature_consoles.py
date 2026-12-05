# Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
# Licensed under GPL-3.0-or-later. See LICENSE for details.
#
# gen_signature_consoles.py - Welt-Konsolen der Signatur-Tasks von Ravenhollow Cemetery (Aufgaben, die es nur dort
# gibt). Je Task ein Einzelbild, transparent, 100 px = 1 Einheit, Fusspunkt unten Mitte.
#
#   graveyard  fixshower   Giesskanne am Blumenbeet eines Grabs      polishruby  zerbrochener Grabstein
#
#   python tools/gen_signature_consoles.py   ->  tools/signature/graveyard/<name>.png

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ATLAS = HERE.parent.parent / "UnknownsAtlas"
sys.path.insert(0, str(ATLAS / "tools"))
import gen_tasks as G                                                     # noqa: E402
from gen_tasks import C, INK                                              # noqa: E402

STONE, STONE_L, STONE_D = (112, 116, 128, 255), (150, 156, 168, 255), (74, 76, 88, 255)
MOSS, MOSS_L = (78, 112, 70, 255), (108, 146, 92, 255)
EARTH, EARTH_D = (84, 64, 52, 255), (58, 44, 38, 255)
BRONZE, BRONZE_L, BRONZE_D = (150, 112, 66, 255), (204, 166, 104, 255), (104, 76, 46, 255)
LEAF, LEAF_D = (70, 120, 78, 255), (46, 84, 58, 255)
PETAL_W, PETAL_V = (236, 232, 240, 255), (156, 120, 190, 255)


def shadow(c, cx, cy, rx, ry=8):
    c.glow(cx, cy, rx, ry, (0, 0, 0, 100), 4)


def flower(c, x, y, col, stem=18):
    c.line([(x, y), (x, y + stem)], INK, 5)
    c.line([(x, y), (x, y + stem)], LEAF, 2)
    c.ell(x + 5, y + stem * 0.6, 5, 3, LEAF, lw=2)
    for dx, dy in ((0, -6), (6, -1), (4, 6), (-4, 6), (-6, -1)):
        c.ell(x + dx, y + dy, 4.5, 4.5, col, lw=2)
    c.ell(x, y, 3, 3, (240, 200, 90, 255), lw=2)


def graveyard_watering():
    c = C(140, 124)
    shadow(c, 70, 112, 60, 9)
    c.ell(84, 102, 46, 14, EARTH, lw=5)                                  # Beet
    c.ell(84, 100, 38, 9, EARTH_D, lw=0)
    for x, y, r in ((44, 110, 8), (62, 115, 8), (84, 117, 9), (106, 115, 8), (124, 109, 8)):   # Steinrand
        c.ell(x, y, r, r * 0.7, STONE, lw=3, sh=(0.25, 0.25))
    for x, y, col in ((88, 72, PETAL_V), (102, 64, PETAL_W), (114, 76, PETAL_V), (124, 68, PETAL_W)):
        flower(c, x, y, col, stem=24)
    body = [(14, 70), (48, 70), (46, 106), (16, 106)]                    # Giesskanne
    c.arc([2, 62, 30, 100], 90, 270, INK, 9)
    c.arc([2, 62, 30, 100], 90, 270, BRONZE_D, 4)
    c.capsule((46, 92), (66, 66), 7, BRONZE, lw=4)                       # Tuelle
    c.ell(68, 63, 7, 5, BRONZE_L, lw=3)
    c.poly(body, BRONZE, lw=5, sh=(0.2, 0.25))
    c.rrect(12, 64, 50, 74, 3, BRONZE_L, lw=4)
    for x, y in ((72, 76), (76, 87), (68, 90)):                          # Tropfen
        c.poly([(x, y - 5), (x + 3, y + 1), (x, y + 4), (x - 3, y + 1)], (150, 200, 230, 255), lw=2)
    c.save("fixshower.png")


def graveyard_headstone():
    c = C(132, 136)
    shadow(c, 62, 124, 56, 9)
    c.rrect(14, 106, 96, 126, 4, STONE_D, lw=5, sh=(0.2, 0.2))           # Sockel
    stump = [(24, 108), (24, 66), (36, 58), (46, 68), (58, 54), (70, 66), (86, 60), (86, 108)]
    c.poly(stump, STONE, lw=5, sh=(0.14, 0.22))                          # stehender Rest mit Bruchkante
    c.line([(46, 68), (50, 84), (44, 96)], INK, 2)
    c.line([(70, 66), (66, 80)], INK, 2)
    for y in (82, 92):
        c.line([(34, y), (76, y)], STONE_D, 3)                           # Reste der Inschrift
    top = [(78, 96), (96, 60), (112, 44), (126, 52), (128, 78), (116, 112), (92, 118)]
    c.poly(top, STONE_L, lw=5, sh=(0.1, 0.24))                           # abgebrochenes Oberteil, angelehnt
    c.line([(104, 62), (112, 70), (120, 62)], STONE_D, 3)                # halbes Kreuz der Inschrift
    c.line([(112, 56), (112, 92)], STONE_D, 3)
    for pts in ([(100, 122), (110, 114), (122, 120), (116, 130), (104, 130)], [(8, 122), (18, 116), (24, 126), (14, 131)]):
        c.poly(pts, STONE, lw=4)                                         # Splitter
    for x, y, r in ((28, 104, 8), (40, 108, 6), (84, 104, 7), (22, 72, 5)):
        c.ell(x, y, r, r * 0.6, MOSS, lw=2)
        c.ell(x - 1, y - 1, r * 0.5, r * 0.3, MOSS_L, lw=0)
    c.save("polishruby.png")


def main():
    G.OUT = HERE / "signature" / "graveyard"
    G.OUT.mkdir(parents=True, exist_ok=True)
    graveyard_watering()
    graveyard_headstone()


if __name__ == "__main__":
    main()
