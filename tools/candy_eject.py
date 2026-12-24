# Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
# Licensed under GPL-3.0-or-later. See LICENSE for details.
#
# candy_eject.py - Regie der Rauswurf-Szene "Die Suessigkeitenschuessel" -> Resources/candy_eject/candy_eject.json.
#
# Gleiches Format wie villa_eject.py und graveyard_eject.py (Objekte mit Keyframes je Eigenschaft, Partikel-Emitter,
# Kamera, Ereignisse), abgespielt von Villa/EjectEngine.cs auf den Vanilla-Karten, sobald die Halloween-Optik an ist
# (Villa/CandyBowlEject.cs). Einheiten: 1 = 180 px der Grafik, Ursprung Bildmitte, y nach oben, sichtbar 11 x 6,2
# bei Zoom 1. Die Grafik erzeugt gen_candy_eject.py, die vier eigenen Klaenge gen_candy_sfx.py (sfx_*.wav, von der
# Engine den Synth-Klaengen vorgezogen); Glimmen, Staub und Wolken kommen aus dem Villa-Satz.
#
# Ablauf (7,6 s): der Ausgeworfene faellt von oben in eine riesige Schuessel voll Halloween-Suessigkeiten, taucht
# unter und kommt wieder hoch. Hinter der Schuessel erhebt sich ein lila Zottelmonster, rollt die Augen, packt ihn
# mit der Pranke, hebt ihn ins Maul und kaut dreimal (Kruemel), schluckt, ruelpst, und nur das Bonbonpapier segelt
# auf den Tisch. Das Maul ist eine Hoehle im Rumpf, der Unterkiefer faehrt davor nach unten; der Spieler steht
# beim Biss vor der Hoehle und wird beim Zuschnappen ausgeblendet.
#
#     python tools/candy_eject.py

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "Resources" / "candy_eject" / "candy_eject.json"
SOUNDS = {"boom", "chime", "clack", "click", "creak", "fire", "grind", "growl", "organ", "owl", "pop", "rush",
          "sizzle", "slam", "splash", "step", "thud", "thunder", "twig", "whoosh", "zap", "roar",
          "rustle", "munch", "gulp", "burp"}                     # die letzten vier: sfx_*.wav aus gen_candy_sfx.py
EASES = {"lin", "in", "out", "io", "back", "inback", "hold"}
PROPS = {"x", "y", "rot", "sx", "sy", "s", "a", "b", "flip", "arc"}
SPRITE_PREFIX = ("cb_eject_", "villa_eject_", "task_eject_")


def key(t, ease="io", **p):
    return [round(t, 3), p, ease]


def em(sprite, z, **kw):
    e = {"sprite": sprite, "z": z}
    e.update(kw)
    return e


def burst(sprite, z, t, n, **kw):
    return em(sprite, z, burst=t, n=n, **kw)


def ev(t, **kw):
    e = {"t": round(t, 3)}
    e.update(kw)
    return e


GLOW, MOTE, PUFF, CLOUD = "villa_eject_glow.png", "villa_eject_mote.png", "villa_eject_puff.png", "villa_eject_cloud.png"
TWIST, TWIST2, BEAN, EYE, PUMP, CORN, LOLLY, CRUMB, WRAPPER = (
    "cb_eject_candy_twist.png", "cb_eject_candy_twist2.png", "cb_eject_candy_bean.png", "cb_eject_candy_eye.png",
    "cb_eject_candy_pump.png", "cb_eject_candy_corn.png", "cb_eject_candy_lolly.png", "cb_eject_crumb.png", "cb_eject_wrapper.png")

FLOOR = -1.25             # Tischplatte
BOWL_X = 0.3
MON_Y = -0.65             # Fuss des Monsters (hinter Tisch und Schuessel; Maul ueber dem Schuesselrand)
MON_START = -8.5          # Start weit unter dem Bild (Augen und Pranken ausserhalb)
EYE_DX, EYE_Y = 0.88, 3.5    # Augen relativ zum Monsterfuss
JAW_Y = 2.7               # Oberkante des Unterkiefers relativ zum Fuss (geschlossen)
PAW_X, PAW_Y = 2.6, 0.5   # Schultern relativ zum Fuss (breit und tief, damit die Pranke in die Schuessel reicht)
PAW_SHOW = 3.05           # ab hier sind die Schultern ueber der Tischkante: Pranken einblenden
PLAYER = (0.9, 0.75)      # Sitzplatz im Haufen, rechts vor der Wange
MOUTH = (1.0, 1.35)       # wohin die Pranke ihn hebt (rechte Maulhaelfte)

# Spielerfarben als Tint fuer die Gummi-Crewmates
BEAN_TINTS = ("#d02020", "#2a48e0", "#2aa050", "#f0e060", "#f08a28", "#8a48d8", "#50f0d8", "#f070c8")

# 23.12.2026: alle Szenen neu gezeichnet (Bilder aus Blender).
# Die Szenen stehen hier als fertige Daten, ungedaempft; Zeiten in Sekunden, Orte in Szeneneinheiten (1 = 180 Bildpunkte).
SCENES = [
    {
     'id': 'bowl',
     'map': 'candy',
     'title': 'Die Suessigkeitenschuessel',
     'length': 7.6,
     'text': [1.3, 2.6],
     'bounds': [12, 8.4],
     'camera': [[0, {'z': 1.02, 'x': 0.2, 'y': 0.0}, 'lin'], [1.4, {'z': 1.06, 'x': 0.3, 'y': 0.05}, 'io'], [2.7, {'z': 1.06, 'x': 0.3, 'y': 0.05}, 'io'], [3.4, {'z': 1.0, 'x': 0.3, 'y': 0.85}, 'out'], [4.6, {'z': 1.06, 'x': 0.5, 'y': 0.9}, 'io'], [5.8, {'z': 1.02, 'x': 0.3, 'y': 0.85}, 'io'], [7.6, {'z': 1.0, 'x': 0.3, 'y': 0.7}, 'lin']],
     'objects': [
         {'id': 'bg', 'sprite': 'cb_eject_pantry_bg.jpg', 'z': -100},
         {'id': 'moonglow', 'sprite': 'villa_eject_glow.png', 'z': -96, 'sx': 1.5, 'sy': 1.5, 'tint': '#d8ccff', 'x': 4.34, 'y': 1.95, 'a': 0.22, 'flicker': {'amp': 0.15, 'f': 0.3}, 's': 1.7969},
         {'id': 'lantern', 'sprite': 'villa_eject_glow.png', 'z': -95, 'sx': 2.0, 'sy': 1.6, 'tint': '#ffa040', 'x': -4.25, 'y': -0.5, 'a': 0.34, 'flicker': {'amp': 0.4, 'f': 7}, 's': 1.7969},
         {'id': 'regal', 'sprite': 'villa_eject_glow.png', 'z': -95, 'sx': 2.6, 'sy': 1.2, 'tint': '#ffc070', 'x': -4.2, 'y': 1.4, 'a': 0.1, 'flicker': {'amp': 0.25, 'f': 1.3}, 's': 1.7969},
         {'id': 'monster', 'z': -33, 'x': 0.3, 'keys': [[0, {'y': -8.5, 'sx': 1, 'sy': 1}, 'hold'], [2.6, {'y': -8.5}, 'hold'], [3.3, {'y': -0.65}, 'out'], [3.42, {'y': -0.8}, 'in'], [3.6, {'y': -0.65}, 'out'], [4.75, {'sy': 1, 'sx': 1}, 'hold'], [4.82, {'sy': 0.95, 'sx': 1.02}, 'out'], [4.95, {'sy': 1, 'sx': 1}, 'io'], [5.08, {'sy': 0.95, 'sx': 1.02}, 'out'], [5.2, {'sy': 1, 'sx': 1}, 'io'], [5.34, {'sy': 0.95, 'sx': 1.02}, 'out'], [5.46, {'sy': 1, 'sx': 1}, 'io'], [5.75, {'sy': 1, 'sx': 1}, 'hold'], [5.9, {'sy': 1.06, 'sx': 0.97}, 'out'], [6.05, {'sy': 1, 'sx': 1}, 'in'], [6.2, {'sy': 0.94, 'sx': 1.04}, 'out'], [6.5, {'sy': 1, 'sx': 1}, 'io']], 'wobble': [{'p': 'sy', 'amp': 0.012, 'f': 1.1, 't0': 3.6, 't1': 7.6}]},
         {'id': 'monschatten', 'sprite': 'villa_eject_glow.png', 'z': -34, 'sx': 7.4, 'sy': 6.4, 'tint': '#07030f', 'x': 0, 'y': 2.3, 'parent': 'monster', 'a': 0.55, 's': 1.7969},
         {'id': 'monbody', 'z': -33, 'sprite': 'cb_eject_monster_body.png', 'pivot': [0.50159, 0.2069], 's': 1.19016, 'x': 0, 'y': 0, 'parent': 'monster'},
         {'id': 'zunge', 'z': -32, 'sprite': 'cb_eject_monster_tongue.png', 'pivot': [0.49144, 0.48462], 's': 1.18941, 'x': 0, 'parent': 'monster', 'wobble': [{'p': 'rot', 'amp': 2.0, 'f': 6, 't0': 6.2, 't1': 6.6}], 'keys': [[0, {'y': 2.68, 'sy': 0.08}, 'hold'], [3.3, {'y': 2.68, 'sy': 0.08}, 'hold'], [3.45, {'y': 2.38, 'sy': 0.405}, 'out'], [3.85, {'y': 2.68, 'sy': 0.08}, 'io'], [4.35, {'y': 2.68, 'sy': 0.08}, 'hold'], [4.55, {'y': 1.83, 'sy': 1.0}, 'out'], [4.75, {'y': 1.83, 'sy': 1.0}, 'hold'], [4.82, {'y': 2.68, 'sy': 0.08}, 'in'], [4.98, {'y': 2.23, 'sy': 0.567}, 'out'], [5.08, {'y': 2.68, 'sy': 0.08}, 'in'], [5.24, {'y': 2.23, 'sy': 0.567}, 'out'], [5.34, {'y': 2.68, 'sy': 0.08}, 'in'], [5.9, {'y': 2.68, 'sy': 0.08}, 'hold'], [6.2, {'y': 1.93, 'sy': 0.892}, 'out'], [6.55, {'y': 2.68, 'sy': 0.08}, 'io']]},
         {'id': 'schnauze_hint', 'z': -28, 'sprite': 'cb_eject_monster_muzzle.png', 'pivot': [0.49323, -3.23881], 's': 1.0866, 'x': 0, 'y': 0, 'parent': 'monster', 'keys': [[0, {'a': 1}, 'hold'], [4.35, {'a': 0}, 'hold']]},
         {'id': 'schnauze_vorn', 'z': 4, 'sprite': 'cb_eject_monster_muzzle.png', 'pivot': [0.49323, -3.23881], 's': 1.0866, 'x': 0, 'y': 0, 'parent': 'monster', 'keys': [[0, {'a': 0}, 'hold'], [4.35, {'a': 1}, 'hold']]},
         {'id': 'jaw', 'z': -27, 'sprite': 'cb_eject_monster_jaw.png', 'pivot': [0.49323, 1.00671], 's': 1.19034, 'x': 0, 'parent': 'monster', 'keys': [[0, {'y': 2.7}, 'hold'], [3.3, {'y': 2.7}, 'hold'], [3.45, {'y': 2.4}, 'out'], [3.85, {'y': 2.7}, 'io'], [4.35, {'y': 2.7}, 'hold'], [4.55, {'y': 1.85}, 'out'], [4.75, {'y': 1.85}, 'hold'], [4.82, {'y': 2.7}, 'in'], [4.98, {'y': 2.25}, 'out'], [5.08, {'y': 2.7}, 'in'], [5.24, {'y': 2.25}, 'out'], [5.34, {'y': 2.7}, 'in'], [5.9, {'y': 2.7}, 'hold'], [6.2, {'y': 1.95}, 'out'], [6.55, {'y': 2.7}, 'io']]},
         {'id': 'lippe_hint', 'z': -26, 'sprite': 'cb_eject_monster_lip.png', 'pivot': [0.49202, 0.5], 's': 1.08675, 'x': 0, 'parent': 'monster', 'keys': [[0, {'y': 2.7}, 'hold'], [3.3, {'y': 2.7}, 'hold'], [3.45, {'y': 2.4}, 'out'], [3.85, {'y': 2.7}, 'io'], [4.35, {'y': 2.7}, 'hold'], [4.55, {'y': 1.85}, 'out'], [4.75, {'y': 1.85}, 'hold'], [4.82, {'y': 2.7}, 'in'], [4.98, {'y': 2.25}, 'out'], [5.08, {'y': 2.7}, 'in'], [5.24, {'y': 2.25}, 'out'], [5.34, {'y': 2.7}, 'in'], [5.9, {'y': 2.7}, 'hold'], [6.2, {'y': 1.95}, 'out'], [6.55, {'y': 2.7}, 'io'], [0, {'a': 1}, 'hold'], [4.56, {'a': 0}, 'hold']]},
         {'id': 'lippe_vorn', 'z': 5, 'sprite': 'cb_eject_monster_lip.png', 'pivot': [0.49202, 0.5], 's': 1.08675, 'x': 0, 'parent': 'monster', 'keys': [[0, {'y': 2.7}, 'hold'], [3.3, {'y': 2.7}, 'hold'], [3.45, {'y': 2.4}, 'out'], [3.85, {'y': 2.7}, 'io'], [4.35, {'y': 2.7}, 'hold'], [4.55, {'y': 1.85}, 'out'], [4.75, {'y': 1.85}, 'hold'], [4.82, {'y': 2.7}, 'in'], [4.98, {'y': 2.25}, 'out'], [5.08, {'y': 2.7}, 'in'], [5.24, {'y': 2.25}, 'out'], [5.34, {'y': 2.7}, 'in'], [5.9, {'y': 2.7}, 'hold'], [6.2, {'y': 1.95}, 'out'], [6.55, {'y': 2.7}, 'io'], [0, {'a': 0}, 'hold'], [4.56, {'a': 1}, 'hold']]},
         {'id': 'pupilL', 'z': -31, 'sprite': 'cb_eject_pupil.png', 'pivot': [0.5, 0.50459], 's': 1.0, 'parent': 'monster', 'keys': [[0, {'x': -1.04, 'y': 3.4}, 'hold'], [3.3, {'x': -1.04, 'y': 3.4}, 'hold'], [3.5, {'x': -0.68, 'y': 3.55}, 'out'], [3.75, {'x': -1.08, 'y': 3.52}, 'io'], [3.95, {'x': -0.68, 'y': 3.3}, 'io'], [4.5, {'x': -0.76, 'y': 3.3}, 'io'], [5.0, {'x': -0.78, 'y': 3.4}, 'io'], [5.7, {'x': -0.78, 'y': 3.4}, 'hold'], [5.9, {'x': -0.88, 'y': 3.72}, 'out'], [6.5, {'x': -0.88, 'y': 3.46}, 'io'], [7.6, {'x': -0.83, 'y': 3.44}, 'lin']]},
         {'id': 'lidL', 'z': -30, 'sprite': 'cb_eject_lid.png', 'pivot': [0.5, 0.19084], 's': 1.08654, 'x': -0.88, 'parent': 'monster', 'sx': -1, 'keys': [[0, {'a': 0}, 'hold'], [5.72, {'a': 1}, 'hold'], [6.2, {'a': 0}, 'hold'], [6.44, {'a': 1}, 'hold'], [6.78, {'a': 0}, 'hold'], [5.72, {'y': 3.6}, 'hold'], [5.92, {'y': 3.46}, 'out'], [6.44, {'y': 3.46}, 'hold'], [6.6, {'y': 3.48}, 'hold'], [6.78, {'y': 3.66}, 'in']]},
         {'id': 'lidzuL', 'z': -29, 'sprite': 'cb_eject_lid_shut.png', 'pivot': [0.47534, 0.5], 's': 1.0878, 'x': -0.88, 'y': 3.5, 'parent': 'monster', 'keys': [[0, {'a': 0}, 'hold'], [3.36, {'a': 1}, 'hold'], [3.44, {'a': 0}, 'hold'], [4.8, {'a': 1}, 'hold'], [4.93, {'a': 0}, 'hold'], [5.06, {'a': 1}, 'hold'], [5.18, {'a': 0}, 'hold'], [5.3, {'a': 1}, 'hold'], [5.56, {'a': 0}, 'hold'], [6.2, {'a': 1}, 'hold'], [6.44, {'a': 0}, 'hold']]},
         {'id': 'pupilR', 'z': -31, 'sprite': 'cb_eject_pupil.png', 'pivot': [0.5, 0.50459], 's': 1.0, 'parent': 'monster', 'keys': [[0, {'x': 0.72, 'y': 3.4}, 'hold'], [3.3, {'x': 0.72, 'y': 3.4}, 'hold'], [3.5, {'x': 1.08, 'y': 3.55}, 'out'], [3.75, {'x': 0.68, 'y': 3.52}, 'io'], [3.95, {'x': 1.08, 'y': 3.3}, 'io'], [4.5, {'x': 1.0, 'y': 3.3}, 'io'], [5.0, {'x': 0.98, 'y': 3.4}, 'io'], [5.7, {'x': 0.98, 'y': 3.4}, 'hold'], [5.9, {'x': 0.88, 'y': 3.72}, 'out'], [6.5, {'x': 0.88, 'y': 3.46}, 'io'], [7.6, {'x': 0.93, 'y': 3.44}, 'lin']]},
         {'id': 'lidR', 'z': -30, 'sprite': 'cb_eject_lid.png', 'pivot': [0.5, 0.19084], 's': 1.08654, 'x': 0.88, 'parent': 'monster', 'sx': 1, 'keys': [[0, {'a': 0}, 'hold'], [5.72, {'a': 1}, 'hold'], [6.2, {'a': 0}, 'hold'], [6.44, {'a': 1}, 'hold'], [6.78, {'a': 0}, 'hold'], [5.72, {'y': 3.6}, 'hold'], [5.92, {'y': 3.46}, 'out'], [6.44, {'y': 3.46}, 'hold'], [6.6, {'y': 3.48}, 'hold'], [6.78, {'y': 3.66}, 'in']]},
         {'id': 'lidzuR', 'z': -29, 'sprite': 'cb_eject_lid_shut.png', 'pivot': [0.47534, 0.5], 's': 1.0878, 'x': 0.88, 'y': 3.5, 'parent': 'monster', 'keys': [[0, {'a': 0}, 'hold'], [3.36, {'a': 1}, 'hold'], [3.44, {'a': 0}, 'hold'], [4.8, {'a': 1}, 'hold'], [4.93, {'a': 0}, 'hold'], [5.06, {'a': 1}, 'hold'], [5.18, {'a': 0}, 'hold'], [5.3, {'a': 1}, 'hold'], [5.56, {'a': 0}, 'hold'], [6.2, {'a': 1}, 'hold'], [6.44, {'a': 0}, 'hold']]},
         {'id': 'pawL', 'z': -22, 'sprite': 'cb_eject_monster_paw.png', 'pivot': [0.47143, 0.16741], 's': 1.0, 'x': -2.6, 'y': 0.5, 'parent': 'monster', 'flip': -1, 'keys': [[0, {'rot': 20}, 'hold'], [3.05, {'rot': 20}, 'hold'], [3.3, {'rot': 20}, 'hold'], [3.5, {'rot': 38}, 'out'], [3.9, {'rot': 22}, 'io'], [4.15, {'rot': 10}, 'out'], [5.6, {'rot': 26}, 'io'], [6.2, {'rot': 44}, 'out'], [6.6, {'rot': 24}, 'io'], [7.6, {'rot': 22}, 'lin'], [0, {'a': 0}, 'hold'], [3.05, {'a': 1}, 'hold']]},
         {'id': 'pawR', 'z': -22, 'sprite': 'cb_eject_monster_paw.png', 'pivot': [0.47143, 0.16741], 's': 1.0, 'x': 2.6, 'y': 0.5, 'parent': 'monster', 'keys': [[0, {'rot': -20}, 'hold'], [3.05, {'rot': -20}, 'hold'], [3.3, {'rot': -20}, 'hold'], [3.5, {'rot': -38}, 'out'], [3.9, {'rot': -18}, 'io'], [4.15, {'rot': 66}, 'out'], [4.55, {'rot': 56}, 'io'], [4.75, {'rot': 48}, 'in'], [4.98, {'rot': -8}, 'out'], [5.6, {'rot': -24}, 'io'], [6.2, {'rot': -40}, 'out'], [6.6, {'rot': -22}, 'io'], [7.6, {'rot': -20}, 'lin'], [0, {'a': 0}, 'hold'], [3.05, {'a': 1}, 'hold'], [4.13, {'a': 0}, 'hold'], [4.99, {'a': 1}, 'hold']]},
         {'id': 'pawR_los', 'z': 14, 'sprite': 'cb_eject_monster_paw.png', 'pivot': [0.47143, 0.16741], 's': 1.0, 'x': 2.6, 'y': 0.5, 'parent': 'monster', 'keys': [[0, {'rot': -20}, 'hold'], [3.05, {'rot': -20}, 'hold'], [3.3, {'rot': -20}, 'hold'], [3.5, {'rot': -38}, 'out'], [3.9, {'rot': -18}, 'io'], [4.15, {'rot': 66}, 'out'], [4.55, {'rot': 56}, 'io'], [4.75, {'rot': 48}, 'in'], [4.98, {'rot': -8}, 'out'], [5.6, {'rot': -24}, 'io'], [6.2, {'rot': -40}, 'out'], [6.6, {'rot': -22}, 'io'], [7.6, {'rot': -20}, 'lin'], [0, {'sy': 1}, 'hold'], [3.95, {'sy': 1}, 'hold'], [4.15, {'sy': 1.05}, 'out'], [4.55, {'sy': 1.17}, 'io'], [4.75, {'sy': 1.13}, 'in'], [4.98, {'sy': 1}, 'out'], [0, {'a': 0}, 'hold'], [4.8, {'a': 1}, 'hold'], [4.99, {'a': 0}, 'hold']]},
         {'id': 'pawR_griff', 'z': -2, 'sprite': 'cb_eject_monster_paw_grab.png', 'pivot': [0.46316, 0.19721], 's': 1.0, 'x': 2.6, 'y': 0.5, 'parent': 'monster', 'keys': [[0, {'rot': -20}, 'hold'], [3.05, {'rot': -20}, 'hold'], [3.3, {'rot': -20}, 'hold'], [3.5, {'rot': -38}, 'out'], [3.9, {'rot': -18}, 'io'], [4.15, {'rot': 66}, 'out'], [4.55, {'rot': 56}, 'io'], [4.75, {'rot': 48}, 'in'], [4.98, {'rot': -8}, 'out'], [5.6, {'rot': -24}, 'io'], [6.2, {'rot': -40}, 'out'], [6.6, {'rot': -22}, 'io'], [7.6, {'rot': -20}, 'lin'], [0, {'sy': 1}, 'hold'], [3.95, {'sy': 1}, 'hold'], [4.15, {'sy': 1.05}, 'out'], [4.55, {'sy': 1.17}, 'io'], [4.75, {'sy': 1.13}, 'in'], [4.98, {'sy': 1}, 'out'], [0, {'a': 0}, 'hold'], [4.13, {'a': 1}, 'hold'], [4.8, {'a': 0}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 2.5, 'f': 7, 't0': 4.15, 't1': 4.75}]},
         {'id': 'pawR_finger', 'z': 15, 'sprite': 'cb_eject_monster_fingers.png', 'pivot': [0.57386, -1.1681], 's': 1.0, 'x': 2.6, 'y': 0.5, 'parent': 'monster', 'keys': [[0, {'rot': -20}, 'hold'], [3.05, {'rot': -20}, 'hold'], [3.3, {'rot': -20}, 'hold'], [3.5, {'rot': -38}, 'out'], [3.9, {'rot': -18}, 'io'], [4.15, {'rot': 66}, 'out'], [4.55, {'rot': 56}, 'io'], [4.75, {'rot': 48}, 'in'], [4.98, {'rot': -8}, 'out'], [5.6, {'rot': -24}, 'io'], [6.2, {'rot': -40}, 'out'], [6.6, {'rot': -22}, 'io'], [7.6, {'rot': -20}, 'lin'], [0, {'sy': 1}, 'hold'], [3.95, {'sy': 1}, 'hold'], [4.15, {'sy': 1.05}, 'out'], [4.55, {'sy': 1.17}, 'io'], [4.75, {'sy': 1.13}, 'in'], [4.98, {'sy': 1}, 'out'], [0, {'a': 0}, 'hold'], [4.13, {'a': 1}, 'hold'], [4.8, {'a': 0}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 2.5, 'f': 7, 't0': 4.15, 't1': 4.75}]},
         {'id': 'table', 'z': -25, 'sprite': 'cb_eject_table_front.png', 'pivot': [0.5, 1], 's': 1.0, 'x': 0.35, 'y': -0.9278},
         {'id': 'bowlBack', 'z': -20, 'sprite': 'cb_eject_bowl_back.png', 'pivot': [0.5, 0.0], 's': 1.08747, 'x': 0.3, 'y': -1.25, 'wobble': [{'p': 'rot', 'amp': 1.2, 'f': 9, 't0': 1.45, 't1': 1.9}]},
         {'id': 'heap', 'z': -15, 'sprite': 'cb_eject_heap.png', 'pivot': [0.49421, 0.39237], 's': 1.0, 'x': 0.3, 'y': -0.1, 'wobble': [{'p': 'sx', 'amp': 0.03, 'f': 9, 't0': 1.45, 't1': 1.95}, {'p': 'sy', 'amp': 0.05, 'f': 9, 't0': 1.45, 't1': 1.95}]},
         {'id': 'heapFront', 'z': 3, 'sprite': 'cb_eject_heap_front.png', 'pivot': [0.42205, 0.63514], 's': 1.0, 'x': 0.9, 'y': 0.05, 'keys': [[0, {'a': 0, 'sy': 1}, 'hold'], [1.5, {'a': 1, 'sy': 0.35}, 'hold'], [1.62, {'sy': 1.22}, 'out'], [1.8, {'sy': 0.94}, 'io'], [1.95, {'sy': 1}, 'io'], [4.13, {'sy': 1}, 'hold'], [4.24, {'sy': 1.15}, 'out'], [4.4, {'sy': 0.96}, 'io'], [4.52, {'sy': 1}, 'io']]},
         {'id': 'bowlFront', 'z': 10, 'sprite': 'cb_eject_bowl_front.png', 'pivot': [0.5, 0.08333], 's': 1.0, 'x': 0.3, 'y': -1.25, 'wobble': [{'p': 'rot', 'amp': 1.2, 'f': 9, 't0': 1.45, 't1': 1.9}]},
         {'id': 'wrapper', 'z': 14, 'sprite': 'cb_eject_wrapper.png', 'pivot': [0.50244, 0.47826], 's': 0.62, 'keys': [[0, {'x': 1.0, 'y': 1.45, 'a': 0, 'rot': 0}, 'hold'], [6.22, {'x': 1.0, 'y': 1.45, 'a': 1}, 'hold'], [6.55, {'x': 1.7, 'y': 2.35, 'rot': 70}, 'out'], [7.38, {'x': 2.72, 'y': -1.16, 'rot': 338}, 'in'], [7.45, {'y': -1.02, 'rot': 352}, 'out'], [7.5, {'y': -1.16, 'rot': 360}, 'in']], 'wobble': [{'p': 'x', 'amp': 0.3, 'f': 1.3, 't0': 6.6, 't1': 7.3}, {'p': 'rot', 'amp': 22, 'f': 1.6, 't0': 6.6, 't1': 7.3}]},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.45, 'sx': 1.0, 'sy': 0.2, 'tint': '#000000', 'a': 0.35, 's': 1.7969},
         {'id': 'faceGlow', 'sprite': 'villa_eject_glow.png', 'z': 11, 'x': 0.3, 'y': -0.63, 'sx': 1.4, 'sy': 0.6, 'tint': '#ffb060', 'a': 0.25, 'flicker': {'amp': 0.5, 'f': 6}, 's': 1.7969},
     ],
     'player': {'hide': 4.78, 'keys': [[0, {'x': 0.9, 'y': 4.8, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'flip': 1}, 'hold'], [0.45, {'x': 0.9, 'y': 4.8}, 'hold'], [1.45, {'x': 0.9, 'y': 0.9, 'rot': -350}, 'in'], [1.6, {'y': 0.45, 'sx': 1.14, 'sy': 0.82, 'rot': -360}, 'out'], [1.85, {'y': 0.85, 'sx': 0.95, 'sy': 1.06}, 'out'], [2.05, {'y': 0.75, 'sx': 1, 'sy': 1}, 'io'], [2.5, {'flip': 1}, 'hold'], [2.52, {'flip': -1}, 'hold'], [3.1, {'flip': -1}, 'hold'], [3.12, {'flip': 1}, 'hold'], [3.4, {'x': 0.9, 'y': 0.75, 'rot': 0}, 'hold'], [3.55, {'y': 1.0, 'sx': 0.9, 'sy': 1.12}, 'out'], [3.7, {'y': 0.75, 'sx': 1.05, 'sy': 0.95}, 'in'], [3.85, {'sx': 1, 'sy': 1}, 'out'], [4.15, {'x': 0.9, 'y': 0.75}, 'hold'], [4.55, {'x': 1.0, 'y': 1.45, 's': 0.88, 'rot': -15}, 'io'], [4.75, {'x': 1.0, 'y': 1.3, 's': 0.8}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.03, 'f': 2.4, 't0': 2.1, 't1': 3.4}, {'p': 'rot', 'amp': 6, 'f': 9, 't0': 4.15, 't1': 4.75}]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -50, 't0': 0, 't1': 7.6, 'rate': 4, 'area': [-5, -1.2, 5, 1.8], 'vel': [-0.06, -0.03, 0.06, 0.06], 'life': [3, 5], 'size': [0.03, 0.06], 'tint': '#d8c0ff', 'a': 0.4},
         {'sprite': 'cb_eject_candy_twist.png', 'z': 3, 'burst': 1.45, 'n': 5, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.42], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3]},
         {'sprite': 'cb_eject_candy_twist2.png', 'z': 3, 'burst': 1.45, 'n': 4, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.42], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3]},
         {'sprite': 'cb_eject_candy_eye.png', 'z': 3, 'burst': 1.45, 'n': 3, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-2.5, 2.5, 2.5, 5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.24, 0.32], 'spin': [-300, 300], 'fade': [0.0, 0.3]},
         {'sprite': 'cb_eject_candy_pump.png', 'z': 3, 'burst': 1.45, 'n': 3, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-2.5, 2.5, 2.5, 5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.26, 0.34], 'spin': [-300, 300], 'fade': [0.0, 0.3]},
         {'sprite': 'cb_eject_candy_corn.png', 'z': 3, 'burst': 1.45, 'n': 4, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.22, 0.3], 'spin': [-500, 500], 'rot': [0, 360], 'fade': [0.0, 0.3]},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 3, 'burst': 1.45, 'n': 1, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.38], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#d02020'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 3, 'burst': 1.45, 'n': 1, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.38], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#2a48e0'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 3, 'burst': 1.45, 'n': 1, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.38], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#2aa050'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 3, 'burst': 1.45, 'n': 1, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.38], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#f0e060'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 3, 'burst': 1.45, 'n': 1, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.38], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#f08a28'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 3, 'burst': 1.45, 'n': 1, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.38], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#8a48d8'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 3, 'burst': 1.45, 'n': 1, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.38], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#50f0d8'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 3, 'burst': 1.45, 'n': 1, 'area': [0.5, 0.6, 1.3, 0.9], 'vel': [-3, 2.5, 3, 5.5], 'acc': [0, -10], 'life': [0.5, 0.9], 'size': [0.3, 0.38], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#f070c8'},
         {'sprite': 'cb_eject_candy_twist.png', 'z': 12, 'burst': 1.47, 'n': 2, 'area': [0.1, 0.7, 1.5, 0.9], 'vel': [-4, 2, 4, 4.5], 'acc': [0, -10], 'life': [0.55, 0.75], 'size': [0.34, 0.42], 'spin': [-400, 400], 'rot': [0, 360], 'fade': [0.0, 0.3]},
         {'sprite': 'cb_eject_candy_lolly.png', 'z': 12, 'burst': 1.47, 'n': 1, 'area': [0.7, 0.8, 1.1, 0.9], 'vel': [1.5, 3, 3, 4.5], 'acc': [0, -10], 'life': [0.6, 0.7], 'size': [0.5, 0.55], 'spin': [-300, -200], 'fade': [0.0, 0.3]},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 12, 'burst': 1.47, 'n': 2, 'area': [0.1, 0.7, 1.5, 0.9], 'vel': [-4, 2, 4, 4.5], 'acc': [0, -10], 'life': [0.55, 0.75], 'size': [0.34, 0.4], 'spin': [-400, 400], 'fade': [0.0, 0.3], 'tint': '#2aa050'},
         {'sprite': 'villa_eject_puff.png', 'z': 2, 'burst': 3.32, 'n': 4, 'area': [-1.6, 0.6, 2.2, 0.9], 'vel': [-0.5, 0.3, 0.5, 0.9], 'drag': 1.5, 'life': [0.6, 1.0], 'size': [0.3, 0.5], 'grow': 0.6, 'tint': '#c8a8ff', 'a': 0.3},
         {'sprite': 'cb_eject_candy_corn.png', 'z': 14, 'burst': 4.84, 'n': 8, 'area': [0.6, 1.2, 1.4, 1.5], 'vel': [-2.2, 0.5, 2.2, 3.2], 'acc': [0, -9], 'life': [0.5, 0.8], 'size': [0.08, 0.16], 'spin': [-600, 600], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#f0e0c0'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 14, 'burst': 5.1, 'n': 7, 'area': [0.6, 1.2, 1.4, 1.5], 'vel': [-2.2, 0.5, 2.2, 3.2], 'acc': [0, -9], 'life': [0.5, 0.8], 'size': [0.08, 0.16], 'spin': [-600, 600], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#f0e0c0'},
         {'sprite': 'cb_eject_candy_bean.png', 'z': 14, 'burst': 5.36, 'n': 7, 'area': [0.6, 1.2, 1.4, 1.5], 'vel': [-2.2, 0.5, 2.2, 3.2], 'acc': [0, -9], 'life': [0.5, 0.8], 'size': [0.08, 0.16], 'spin': [-600, 600], 'rot': [0, 360], 'fade': [0.0, 0.3], 'tint': '#f0e0c0'},
         {'sprite': 'cb_eject_candy_corn.png', 'z': 14, 'burst': 4.84, 'n': 2, 'area': [0.7, 1.2, 1.3, 1.4], 'vel': [-2, 1, 2, 3], 'acc': [0, -9], 'life': [0.5, 0.7], 'size': [0.16, 0.22], 'spin': [-500, 500], 'fade': [0.0, 0.3]},
         {'sprite': 'cb_eject_candy_eye.png', 'z': 14, 'burst': 5.1, 'n': 1, 'area': [0.7, 1.2, 1.3, 1.4], 'vel': [-2, 1, 2, 3], 'acc': [0, -9], 'life': [0.5, 0.7], 'size': [0.18, 0.22], 'spin': [-500, 500], 'fade': [0.0, 0.3]},
         {'sprite': 'villa_eject_puff.png', 'z': 13, 'burst': 6.22, 'n': 7, 'area': [0.0, 1.3, 0.8, 1.6], 'vel': [-0.7, 0.8, 0.7, 1.7], 'drag': 1.0, 'life': [1.0, 1.6], 'size': [0.4, 0.8], 'grow': 0.5, 'tint': '#b8e8a0', 'a': 0.45},
         {'sprite': 'villa_eject_mote.png', 'z': 13, 't0': 6.25, 't1': 6.8, 'rate': 14, 'area': [0.0, 1.3, 0.8, 1.7], 'vel': [-0.4, 0.6, 0.4, 1.4], 'life': [0.6, 1.1], 'size': [0.04, 0.08], 'tint': '#c8ffb0', 'a': 0.6},
     ],
     'events': [
         {'t': 0.5, 'sound': 'whoosh', 'vol': 0.5},
         {'t': 1.45, 'sound': 'rustle', 'vol': 0.8},
         {'t': 1.45, 'sound': 'thud', 'vol': 0.35, 'shake': [0.3, 0.06]},
         {'t': 1.78, 'sound': 'pop', 'vol': 0.4},
         {'t': 2.6, 'sound': 'growl', 'vol': 0.7},
         {'t': 2.7, 'sound': 'rush', 'vol': 0.35},
         {'t': 3.3, 'sound': 'thud', 'vol': 0.6, 'shake': [0.4, 0.12]},
         {'t': 3.45, 'sound': 'roar', 'vol': 0.5},
         {'t': 3.55, 'sound': 'pop', 'vol': 0.5},
         {'t': 3.95, 'sound': 'whoosh', 'vol': 0.5},
         {'t': 4.15, 'sound': 'rustle', 'vol': 0.5},
         {'t': 4.4, 'sound': 'growl', 'vol': 0.4},
         {'t': 4.8, 'sound': 'munch', 'vol': 0.9, 'shake': [0.2, 0.05]},
         {'t': 5.06, 'sound': 'munch', 'vol': 0.8},
         {'t': 5.32, 'sound': 'munch', 'vol': 0.85},
         {'t': 5.8, 'sound': 'gulp', 'vol': 0.9},
         {'t': 6.2, 'sound': 'burp', 'vol': 1.0, 'shake': [0.5, 0.08]},
         {'t': 7.5, 'sound': 'click', 'vol': 0.3},
     ],
    },
]


# ============================================================================ Pruefung, Daempfung, Ausgabe

def lint():
    errors = 0

    def err(msg):
        nonlocal errors
        errors += 1
        print("FEHLER:", msg)

    ids = set()
    for sc in SCENES:
        if sc["id"] in ids:
            err(f"Szene {sc['id']} doppelt")
        ids.add(sc["id"])
        pl = sc.get("player", {})
        for o in sc["objects"] + [dict(pl, id="player")] + [{"id": "camera", "keys": sc["camera"]}]:
            for t, props, ease in o.get("keys", []):
                if ease not in EASES:
                    err(f"{sc['id']}/{o['id']}: ease {ease}")
                if t < 0 or t > sc["length"] + 0.01:
                    err(f"{sc['id']}/{o['id']}: Key bei {t}s ausserhalb der Szene")
                for pr in props:
                    if pr not in PROPS and not (o["id"] == "camera" and pr == "z"):
                        err(f"{sc['id']}/{o['id']}: Eigenschaft {pr}")
            if o.get("sprite") and not o["sprite"].startswith(SPRITE_PREFIX):
                err(f"{sc['id']}/{o['id']}: Sprite {o['sprite']}")
        for e in sc["emitters"]:
            if "burst" in e:
                if "n" not in e:
                    err(f"{sc['id']}: burst ohne n ({e['sprite']})")
                elif e["burst"] > sc["length"]:
                    err(f"{sc['id']}: burst nach Szenenende")
            elif not {"t0", "t1", "rate"} <= set(e):
                err(f"{sc['id']}: Emitter ohne t0/t1/rate ({e['sprite']})")
            if not e["sprite"].startswith(SPRITE_PREFIX):
                err(f"{sc['id']}: Emitter-Sprite {e['sprite']}")
        for e in sc["events"]:
            if "sound" in e and e["sound"] not in SOUNDS:
                err(f"{sc['id']}: Klang {e['sound']} kennt die Engine nicht")
            if e["t"] > sc["length"] + 0.01:
                err(f"{sc['id']}: Ereignis bei {e['t']}s ausserhalb der Szene")
            if "flash" in e and (len(e["flash"]) != 3 or not e["flash"][0].startswith("#")):
                err(f"{sc['id']}: flash {e['flash']}")
            if "shake" in e and len(e["shake"]) != 2:
                err(f"{sc['id']}: shake {e['shake']}")
    res = Path(__file__).resolve().parent.parent / "Resources"
    for name in sprites():
        if not ((res / "candy_eject" / name).exists() or (res / "villa" / name).exists()):
            err(f"Sprite-Datei fehlt: {name}")
    for snd in ("rustle", "munch", "gulp", "burp"):
        if not (res / "candy_eject" / f"sfx_{snd}.wav").exists():
            err(f"Klangdatei fehlt: sfx_{snd}.wav (python tools/gen_candy_sfx.py)")
    return errors


def sprites():
    names = set()
    for sc in SCENES:
        for o in sc["objects"]:
            if o.get("sprite"):
                names.add(o["sprite"])
        for e in sc["emitters"]:
            names.add(e["sprite"])
    return sorted(names)


# Daempfung aller Effekte (gleiche Werte wie Villa und Friedhof)
FX = {"shake": 0.55, "flash": 0.55, "flicker": 0.65, "glow": 0.9, "rate": 0.75, "burst": 0.8, "palpha": 0.85,
      "vignette": 0.6, "volume": 0.55}


def damp(sc):
    for e in sc["events"]:
        if "shake" in e:
            e["shake"] = [e["shake"][0], round(e["shake"][1] * FX["shake"], 4)]
        if "flash" in e:
            e["flash"] = [e["flash"][0], round(e["flash"][1] * FX["flash"], 3), e["flash"][2]]
        if "vol" in e:
            e["vol"] = round(e["vol"] * FX["volume"], 3)
    for o in sc["objects"]:
        if "flicker" in o:
            o["flicker"] = dict(o["flicker"], amp=round(o["flicker"]["amp"] * FX["flicker"], 3))
        if o.get("sprite") == GLOW:
            if "a" in o:
                o["a"] = round(o["a"] * FX["glow"], 3)
            for k in o.get("keys", []):
                if "a" in k[1]:
                    k[1] = dict(k[1], a=round(k[1]["a"] * FX["glow"], 3))
    for em_ in sc["emitters"]:
        if "rate" in em_:
            em_["rate"] = round(em_["rate"] * FX["rate"], 2)
        if "n" in em_:
            em_["n"] = max(1, round(em_["n"] * FX["burst"]))
        em_["a"] = round(em_.get("a", 1) * FX["palpha"], 3)


def main():
    n = lint()
    if n:
        raise SystemExit(f"{n} Fehler in den Szenen")
    for sc in SCENES:
        damp(sc)
    doc = {"version": 1, "ppu": 180, "cinema": {"top": 0.8, "bottom": 0.55, "in": 0.45, "vignette": FX["vignette"]}, "scenes": SCENES}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(OUT, f"{OUT.stat().st_size / 1024:.1f} KB, {len(SCENES)} scenes")
    for sc in SCENES:
        print(f"  {sc['id']:16s} {sc['length']:.1f} s  {'skip' if sc.get('skip') else 'player'}  {sc['title']}")
    print("  sprites:", ", ".join(sprites()))


if __name__ == "__main__":
    main()
