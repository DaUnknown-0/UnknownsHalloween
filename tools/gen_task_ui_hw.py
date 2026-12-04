# Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
# Licensed under GPL-3.0-or-later. See LICENSE for details.
#
# gen_task_ui_hw.py - Titelschilder der Minispiele fuer Hollowmere Manor und Ravenhollow Cemetery.
#
# Die gemeinsame Rueckmeldung (Schild, Punkte, Leiste, Stempel) zeichnet Unknown's Atlas (tools/gen_task_ui.py);
# TaskArt der Karte leitet "task_ui_plaque.png" auf das Schild hier um. Kontrakt wie dort: 480 x 72, helles
# Schriftfeld x 46..434, y 12..60.
#
#   python tools/gen_task_ui_hw.py   ->  Resources/villa/task_ui_plaque_villa.png, Resources/graveyard/task_ui_plaque_gy.png

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ATLAS = HERE.parent.parent / "UnknownsAtlas"
sys.path.insert(0, str(ATLAS / "tools"))
import gen_tasks as G                                           # noqa: E402
import gen_task_ui as UI                                        # noqa: E402

RES = HERE.parent / "Resources"
WALNUT = (104, 72, 46, 255)
BRASS, BRASS_L = (172, 138, 72, 255), (220, 194, 122, 255)
PARCH = (226, 214, 180, 255)
STONE, STONE_L = (96, 100, 112, 255), (132, 138, 152, 255)
MOON = (222, 226, 234, 255)
MOSS, MOSS_L = (72, 112, 60, 255), (110, 150, 84, 255)
WEB = (236, 232, 222, 150)


def cobweb(c):
    """Spinnweben in der rechten oberen Ecke, wie auf der Tafel der Villa."""
    ox, oy = UI.PW - 9, 9
    rays = [180, 158, 136, 114, 92]
    for a in rays:
        r = math.radians(a)
        c.line([(ox, oy), (ox + math.cos(r) * 46, oy + math.sin(r) * 46)], WEB, 1.2)
    for rad in (14, 26, 38):
        pts = [(ox + math.cos(math.radians(a)) * rad, oy + math.sin(math.radians(a)) * rad) for a in rays]
        c.line(pts, WEB, 1.2)


def moss(c):
    for x, y, r in ((16, UI.PH - 14, 6), (26, UI.PH - 10, 5), (UI.PW - 40, UI.PH - 11, 6), (UI.PW - 30, UI.PH - 15, 4)):
        c.ell(x, y, r, r * 0.8, MOSS, lw=2)
        c.ell(x - 1, y - 1, r * 0.45, r * 0.35, MOSS_L, lw=0)


def main():
    G.OUT = RES / "villa"
    UI.plaque("task_ui_plaque_villa.png", WALNUT, PARCH, BRASS_L, line=BRASS, grain=True, deco=cobweb)
    G.OUT = RES / "graveyard"
    UI.plaque("task_ui_plaque_gy.png", STONE, MOON, STONE_L, deco=moss)


if __name__ == "__main__":
    main()
