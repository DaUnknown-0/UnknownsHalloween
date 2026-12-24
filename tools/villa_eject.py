# Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
# Licensed under GPL-3.0-or-later. See LICENSE for details.
#
# villa_eject.py - Regie der Rauswurf-Szenen auf Hollowmere Manor -> Resources/villa/villa_eject.json.
#
# Gleiches Format wie UnknownsAtlas/tools/eject_scenes.py (dort steht die Formatbeschreibung): Objekte mit
# Keyframes je Eigenschaft, Partikel-Emitter, Kamera, Ereignisse. Abgespielt von Villa/EjectEngine.cs
# (Spiel) und tools/villa_theater/index.html (Vorschau). Einheiten: 1 = 180 px der Grafik, Ursprung
# Bildmitte, y nach oben, sichtbar 11 x 6,2 bei Zoom 1. Die Grafik erzeugt gen_villa_eject.py.
#
# Stimmung: Horrorfilm-Set in einer Spukvilla, kalt und entsaettigt, Kerzen und Scheinwerfer als warme
# Inseln, Gewitter und Mondlicht. Vier Szenen mit Spieler, zwei Skip-Szenen ohne Spieler.
# Klaenge: nur die Namen, die die Engine synthetisiert (siehe SOUNDS).
#
#     python tools/villa_eject.py

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "Resources" / "villa" / "villa_eject.json"
SOUNDS = {"boom", "chime", "clack", "click", "creak", "fire", "grind", "growl", "organ", "owl", "pop", "rush",
          "sizzle", "slam", "splash", "step", "thud", "thunder", "twig", "whoosh", "zap"}
EASES = {"lin", "in", "out", "io", "back", "inback", "hold"}
PROPS = {"x", "y", "rot", "sx", "sy", "s", "a", "b", "flip", "arc"}


def key(t, ease="io", **p):
    return [t, p, ease]


def em(sprite, z, **kw):
    e = {"sprite": sprite, "z": z}
    e.update(kw)
    return e


def burst(sprite, z, t, n, **kw):
    return em(sprite, z, burst=t, n=n, **kw)


def ev(t, **kw):
    e = {"t": t}
    e.update(kw)
    return e


def steps(t0, t1, n, vol=0.2):
    """Schritte in gleichmaessigem Abstand."""
    return [ev(round(t0 + (t1 - t0) * k / max(1, n - 1), 2), sound="step", vol=vol) for k in range(n)]


GLOW, MOTE, PUFF, STREAK, DROP, RIPPLE, LEAF, FLAME, MIST, PX, CONE, SWIRL, EYES, SHADOW, BOLT, CLOUD = (
    "villa_eject_glow.png", "villa_eject_mote.png", "villa_eject_puff.png", "villa_eject_streak.png",
    "villa_eject_droplet.png", "villa_eject_ripple.png", "villa_eject_leaf.png", "villa_eject_flame.png",
    "villa_eject_mist.png", "villa_eject_px.png", "villa_eject_cone.png", "villa_eject_swirl.png",
    "villa_eject_eyes.png", "villa_eject_shadow.png", "villa_eject_bolt.png", "villa_eject_cloud.png")

FLOOR_Y = -0.75          # Mitte der Spielerfigur, wenn sie auf dem Boden steht (Boden bei -1,25)
# 23.12.2026: alle Szenen neu gezeichnet (Bilder aus Blender).
# Die Szenen stehen hier als fertige Daten, ungedaempft; Zeiten in Sekunden, Orte in Szeneneinheiten (1 = 180 Bildpunkte).
SCENES = [
    {
     'id': 'window',
     'map': 'villa',
     'title': 'Aus dem Fenster',
     'length': 6.6,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.06, 'x': -0.8, 'y': -0.2}, 'lin'], [2.2, {'z': 1.08, 'x': -0.2, 'y': -0.1}, 'io'], [3.3, {'z': 1.12, 'x': 0.6, 'y': 0.1}, 'out'], [4.2, {'z': 1.16, 'x': 0.9, 'y': 0.2}, 'io'], [6.6, {'z': 1.1, 'x': 0.5, 'y': 0.0}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'villa_eject_window_bg.jpg', 'z': -100},
         {'id': 'sky', 'sprite': 'villa_eject_glow.png', 'z': -80, 'x': 1.8, 'y': 1.0, 'sx': 2.6, 'sy': 3.0, 'tint': '#aebfe6', 'keys': [[0, {'a': 0.1}, 'hold'], [2.25, {'a': 0.1}, 'hold'], [2.3, {'a': 0.9}, 'out'], [2.55, {'a': 0.15}, 'io'], [2.7, {'a': 0.6}, 'out'], [3.1, {'a': 0.1}, 'io'], [4.25, {'a': 0.1}, 'hold'], [4.3, {'a': 0.95}, 'out'], [4.7, {'a': 0.12}, 'io'], [5.7, {'a': 0.12}, 'hold'], [5.75, {'a': 0.45}, 'out'], [6.1, {'a': 0.1}, 'io']], 's': 1.7969},
         {'id': 'bolt', 'sprite': 'villa_eject_bolt.png', 'z': -78, 'x': 2.15, 'y': 1.42, 's': 1.05, 'keys': [[0, {'a': 0}, 'hold'], [2.28, {'a': 0}, 'hold'], [2.3, {'a': 1}, 'hold'], [2.42, {'a': 0.35}, 'hold'], [2.5, {'a': 0}, 'hold']]},
         {'id': 'bolt2', 'sprite': 'villa_eject_bolt.png', 'z': -78, 'x': 1.35, 'y': 1.45, 's': 1.0, 'sx': -1, 'keys': [[0, {'a': 0}, 'hold'], [4.28, {'a': 0}, 'hold'], [4.3, {'a': 1}, 'hold'], [4.4, {'a': 0.4}, 'hold'], [4.5, {'a': 0}, 'hold']]},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.5, 'sx': 1.1, 'sy': 0.22, 'tint': '#000000', 'a': 0.5, 's': 1.7969},
         {'id': 'bodenlicht', 'sprite': 'villa_eject_glow.png', 'z': -50, 'sx': 3.4, 'sy': 1.3, 'tint': '#9fc4ff', 'x': 0.9, 'y': -1.55, 'keys': [[0, {'a': 0.042}, 'hold'], [2.25, {'a': 0.042}, 'hold'], [2.3, {'a': 0.378}, 'out'], [2.55, {'a': 0.063}, 'io'], [2.7, {'a': 0.252}, 'out'], [3.1, {'a': 0.042}, 'io'], [4.25, {'a': 0.042}, 'hold'], [4.3, {'a': 0.399}, 'out'], [4.7, {'a': 0.05}, 'io'], [5.7, {'a': 0.05}, 'hold'], [5.75, {'a': 0.189}, 'out'], [6.1, {'a': 0.042}, 'io']], 's': 1.7969},
         {'id': 'wandlicht', 'sprite': 'villa_eject_glow.png', 'z': -50, 'sx': 5.2, 'sy': 4.6, 'tint': '#9fc4ff', 'x': 1.8, 'y': 1.0, 'keys': [[0, {'a': 0.021}, 'hold'], [2.25, {'a': 0.021}, 'hold'], [2.3, {'a': 0.189}, 'out'], [2.55, {'a': 0.032}, 'io'], [2.7, {'a': 0.126}, 'out'], [3.1, {'a': 0.021}, 'io'], [4.25, {'a': 0.021}, 'hold'], [4.3, {'a': 0.2}, 'out'], [4.7, {'a': 0.025}, 'io'], [5.7, {'a': 0.025}, 'hold'], [5.75, {'a': 0.095}, 'out'], [6.1, {'a': 0.021}, 'io']], 's': 1.7969},
         {'id': 'cglow', 'sprite': 'villa_eject_glow.png', 'z': -60, 'sx': 3.0, 'sy': 2.8, 'tint': '#ffc274', 'x': -3.3, 'y': 0.85, 'keys': [[0, {'a': 0.38}, 'hold'], [3.0, {'a': 0.38}, 'hold'], [3.12, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 6}, 's': 1.7969},
         {'id': 'cdunkel', 'sprite': 'villa_eject_glow.png', 'z': -61, 'sx': 6.5, 'sy': 6.0, 'tint': '#0a0614', 'x': -3.3, 'y': 0.85, 'keys': [[0, {'a': 0}, 'hold'], [3.02, {'a': 0}, 'hold'], [3.2, {'a': 0.62}, 'out']], 's': 1.7969},
         {'id': 'cdunkel2', 'sprite': 'villa_eject_glow.png', 'z': -61, 'sx': 3.2, 'sy': 3.6, 'tint': '#0a0614', 'x': -3.35, 'y': -2.2, 'keys': [[0, {'a': 0}, 'hold'], [3.02, {'a': 0}, 'hold'], [3.2, {'a': 0.66}, 'out']], 's': 1.7969},
         {'id': 'cflame', 'sprite': 'villa_eject_candlelight.png', 'z': -58, 'x': -3.3, 'y': 0.64, 'pivot': [0.5, 0.03], 's': 0.5, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 6.1, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 8.3, 'ph': 0.0}, {'p': 'rot', 'amp': 5, 'f': 2.7, 'ph': 0.0}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 2.57, 't1': 3.07, 'ph': 0.0}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [2.97, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [3.04, {'sx': 1.6, 'sy': 0.4}, 'out'], [3.1, {'sx': 0.7, 'sy': 1.15}, 'out'], [3.11, {'a': 0}, 'hold']]},
         {'id': 'zuL', 'z': -6, 'sprite': 'villa_eject_shutter.png', 'pivot': [0.052, 0.49909], 's': 1.19048, 'x': 0.5, 'y': 1.0, 'keys': [[0, {'a': 1}, 'hold'], [2.96, {'a': 0}, 'hold'], [5.01, {'a': 1}, 'hold'], [0, {'sx': 1}, 'hold'], [2.88, {'sx': 1}, 'hold'], [2.96, {'sx': 0.42}, 'in'], [5.01, {'sx': 0.42}, 'hold'], [5.06, {'sx': 1}, 'in'], [5.13, {'sx': 0.9}, 'out'], [5.2, {'sx': 1}, 'in'], [5.26, {'sx': 0.965}, 'out'], [5.32, {'sx': 1}, 'in']], 'wobble': [{'p': 'sx', 'amp': 0.012, 'f': 9, 't0': 2.35, 't1': 2.85, 'ph': 0}]},
         {'id': 'offenL', 'z': -6, 'sprite': 'villa_eject_shutter_open.png', 'pivot': [0.91473, 0.4975], 's': 1.19444, 'x': 0.5, 'y': 1.0, 'keys': [[0, {'a': 0}, 'hold'], [2.96, {'a': 1}, 'hold'], [5.01, {'a': 0}, 'hold'], [2.96, {'sx': 0.5}, 'hold'], [3.05, {'sx': 1.45}, 'out'], [3.2, {'sx': 0.72}, 'io'], [3.36, {'sx': 1.12}, 'io'], [3.52, {'sx': 1}, 'io'], [4.9, {'sx': 1}, 'hold'], [5.01, {'sx': 0.45}, 'in']], 'wobble': [{'p': 'sx', 'amp': 0.1, 'f': 3.1, 't0': 3.4, 't1': 4.9, 'ph': 0}]},
         {'id': 'zuR', 'z': -6, 'sprite': 'villa_eject_shutter.png', 'pivot': [0.052, 0.49909], 's': 1.19048, 'x': 3.1, 'y': 1.0, 'keys': [[0, {'a': 1}, 'hold'], [2.995, {'a': 0}, 'hold'], [5.027, {'a': 1}, 'hold'], [0, {'sx': -1}, 'hold'], [2.915, {'sx': -1}, 'hold'], [2.995, {'sx': -0.42}, 'in'], [5.027, {'sx': -0.42}, 'hold'], [5.06, {'sx': -1}, 'in'], [5.13, {'sx': -0.9}, 'out'], [5.2, {'sx': -1}, 'in'], [5.26, {'sx': -0.965}, 'out'], [5.32, {'sx': -1}, 'in']], 'wobble': [{'p': 'sx', 'amp': 0.012, 'f': 9, 't0': 2.35, 't1': 2.85, 'ph': 1.4}]},
         {'id': 'offenR', 'z': -6, 'sprite': 'villa_eject_shutter_open.png', 'pivot': [0.91473, 0.4975], 's': 1.19444, 'x': 3.1, 'y': 1.0, 'keys': [[0, {'a': 0}, 'hold'], [2.995, {'a': 1}, 'hold'], [5.027, {'a': 0}, 'hold'], [2.995, {'sx': -0.5}, 'hold'], [3.085, {'sx': -1.45}, 'out'], [3.235, {'sx': -0.72}, 'io'], [3.395, {'sx': -1.12}, 'io'], [3.555, {'sx': -1}, 'io'], [4.935, {'sx': -1}, 'hold'], [5.027, {'sx': -0.45}, 'in']], 'wobble': [{'p': 'sx', 'amp': 0.1, 'f': 3.415, 't0': 3.4, 't1': 4.9, 'ph': 1.05}]},
         {'id': 'ruhigL', 'z': -5, 'sprite': 'villa_eject_curtain.png', 'pivot': [0.50926, 0.99168], 's': 1.24855, 'x': 0.25, 'y': 2.62, 'sx': 1, 'keys': [[0, {'a': 1}, 'hold'], [3.0, {'a': 0}, 'hold'], [5.34, {'a': 1}, 'hold'], [0, {'rot': 0}, 'hold'], [2.92, {'rot': 0}, 'hold'], [3.0, {'rot': -13}, 'in'], [5.34, {'rot': -10}, 'hold'], [5.56, {'rot': 7}, 'io'], [5.8, {'rot': -4}, 'io'], [6.05, {'rot': 2}, 'io'], [6.3, {'rot': 0}, 'io']]},
         {'id': 'windL0', 'z': -5, 'sprite': 'villa_eject_curtain_wind0.png', 'pivot': [0.80909, 0.98249], 's': 1.78571, 'x': 0.25, 'y': 2.62, 'sx': 1, 'keys': [[0, {'a': 0}, 'hold'], [3.0, {'a': 1}, 'hold'], [3.085, {'a': 0}, 'hold'], [3.34, {'a': 1}, 'hold'], [3.425, {'a': 0}, 'hold'], [3.68, {'a': 1}, 'hold'], [3.765, {'a': 0}, 'hold'], [4.02, {'a': 1}, 'hold'], [4.105, {'a': 0}, 'hold'], [4.36, {'a': 1}, 'hold'], [4.445, {'a': 0}, 'hold'], [4.7, {'a': 1}, 'hold'], [4.785, {'a': 0}, 'hold'], [5.04, {'a': 1}, 'hold'], [5.125, {'a': 0}, 'hold'], [3.0, {'rot': 10}, 'hold'], [3.14, {'rot': -12}, 'out'], [3.4, {'rot': 5}, 'io'], [3.9, {'rot': -7}, 'io'], [4.4, {'rot': 6}, 'io'], [4.8, {'rot': -5}, 'io'], [5.08, {'rot': -3}, 'hold'], [5.34, {'rot': 20}, 'in']]},
         {'id': 'windL1', 'z': -5, 'sprite': 'villa_eject_curtain_wind1.png', 'pivot': [0.78788, 0.98454], 's': 1.787, 'x': 0.25, 'y': 2.62, 'sx': 1, 'keys': [[0, {'a': 0}, 'hold'], [3.085, {'a': 1}, 'hold'], [3.17, {'a': 0}, 'hold'], [3.255, {'a': 1}, 'hold'], [3.34, {'a': 0}, 'hold'], [3.425, {'a': 1}, 'hold'], [3.51, {'a': 0}, 'hold'], [3.595, {'a': 1}, 'hold'], [3.68, {'a': 0}, 'hold'], [3.765, {'a': 1}, 'hold'], [3.85, {'a': 0}, 'hold'], [3.935, {'a': 1}, 'hold'], [4.02, {'a': 0}, 'hold'], [4.105, {'a': 1}, 'hold'], [4.19, {'a': 0}, 'hold'], [4.275, {'a': 1}, 'hold'], [4.36, {'a': 0}, 'hold'], [4.445, {'a': 1}, 'hold'], [4.53, {'a': 0}, 'hold'], [4.615, {'a': 1}, 'hold'], [4.7, {'a': 0}, 'hold'], [4.785, {'a': 1}, 'hold'], [4.87, {'a': 0}, 'hold'], [4.955, {'a': 1}, 'hold'], [5.04, {'a': 0}, 'hold'], [5.125, {'a': 1}, 'hold'], [5.21, {'a': 0}, 'hold'], [5.295, {'a': 1}, 'hold'], [5.34, {'a': 0}, 'hold'], [3.0, {'rot': 10}, 'hold'], [3.14, {'rot': -12}, 'out'], [3.4, {'rot': 5}, 'io'], [3.9, {'rot': -7}, 'io'], [4.4, {'rot': 6}, 'io'], [4.8, {'rot': -5}, 'io'], [5.08, {'rot': -3}, 'hold'], [5.34, {'rot': 20}, 'in']]},
         {'id': 'windL2', 'z': -5, 'sprite': 'villa_eject_curtain_wind2.png', 'pivot': [0.78615, 0.98432], 's': 1.78545, 'x': 0.25, 'y': 2.62, 'sx': 1, 'keys': [[0, {'a': 0}, 'hold'], [3.17, {'a': 1}, 'hold'], [3.255, {'a': 0}, 'hold'], [3.51, {'a': 1}, 'hold'], [3.595, {'a': 0}, 'hold'], [3.85, {'a': 1}, 'hold'], [3.935, {'a': 0}, 'hold'], [4.19, {'a': 1}, 'hold'], [4.275, {'a': 0}, 'hold'], [4.53, {'a': 1}, 'hold'], [4.615, {'a': 0}, 'hold'], [4.87, {'a': 1}, 'hold'], [4.955, {'a': 0}, 'hold'], [5.21, {'a': 1}, 'hold'], [5.295, {'a': 0}, 'hold'], [3.0, {'rot': 10}, 'hold'], [3.14, {'rot': -12}, 'out'], [3.4, {'rot': 5}, 'io'], [3.9, {'rot': -7}, 'io'], [4.4, {'rot': 6}, 'io'], [4.8, {'rot': -5}, 'io'], [5.08, {'rot': -3}, 'hold'], [5.34, {'rot': 20}, 'in']]},
         {'id': 'ruhigR', 'z': -5, 'sprite': 'villa_eject_curtain.png', 'pivot': [0.50926, 0.99168], 's': 1.24855, 'x': 3.35, 'y': 2.62, 'sx': -1, 'keys': [[0, {'a': 1}, 'hold'], [3.0, {'a': 0}, 'hold'], [5.34, {'a': 1}, 'hold'], [0, {'rot': 0}, 'hold'], [2.92, {'rot': 0}, 'hold'], [3.0, {'rot': 13}, 'in'], [5.34, {'rot': 10}, 'hold'], [5.56, {'rot': -7}, 'io'], [5.8, {'rot': 4}, 'io'], [6.05, {'rot': -2}, 'io'], [6.3, {'rot': 0}, 'io']]},
         {'id': 'windR0', 'z': -5, 'sprite': 'villa_eject_curtain_wind0.png', 'pivot': [0.80909, 0.98249], 's': 1.78571, 'x': 3.35, 'y': 2.62, 'sx': -1, 'keys': [[0, {'a': 0}, 'hold'], [3.255, {'a': 1}, 'hold'], [3.34, {'a': 0}, 'hold'], [3.595, {'a': 1}, 'hold'], [3.68, {'a': 0}, 'hold'], [3.935, {'a': 1}, 'hold'], [4.02, {'a': 0}, 'hold'], [4.275, {'a': 1}, 'hold'], [4.36, {'a': 0}, 'hold'], [4.615, {'a': 1}, 'hold'], [4.7, {'a': 0}, 'hold'], [4.955, {'a': 1}, 'hold'], [5.04, {'a': 0}, 'hold'], [5.295, {'a': 1}, 'hold'], [5.34, {'a': 0}, 'hold'], [3.0, {'rot': -10}, 'hold'], [3.14, {'rot': 12}, 'out'], [3.4, {'rot': -5}, 'io'], [3.9, {'rot': 7}, 'io'], [4.4, {'rot': -6}, 'io'], [4.8, {'rot': 5}, 'io'], [5.08, {'rot': 3}, 'hold'], [5.34, {'rot': -20}, 'in']]},
         {'id': 'windR1', 'z': -5, 'sprite': 'villa_eject_curtain_wind1.png', 'pivot': [0.78788, 0.98454], 's': 1.787, 'x': 3.35, 'y': 2.62, 'sx': -1, 'keys': [[0, {'a': 0}, 'hold'], [3.0, {'a': 1}, 'hold'], [3.085, {'a': 0}, 'hold'], [3.17, {'a': 1}, 'hold'], [3.255, {'a': 0}, 'hold'], [3.34, {'a': 1}, 'hold'], [3.425, {'a': 0}, 'hold'], [3.51, {'a': 1}, 'hold'], [3.595, {'a': 0}, 'hold'], [3.68, {'a': 1}, 'hold'], [3.765, {'a': 0}, 'hold'], [3.85, {'a': 1}, 'hold'], [3.935, {'a': 0}, 'hold'], [4.02, {'a': 1}, 'hold'], [4.105, {'a': 0}, 'hold'], [4.19, {'a': 1}, 'hold'], [4.275, {'a': 0}, 'hold'], [4.36, {'a': 1}, 'hold'], [4.445, {'a': 0}, 'hold'], [4.53, {'a': 1}, 'hold'], [4.615, {'a': 0}, 'hold'], [4.7, {'a': 1}, 'hold'], [4.785, {'a': 0}, 'hold'], [4.87, {'a': 1}, 'hold'], [4.955, {'a': 0}, 'hold'], [5.04, {'a': 1}, 'hold'], [5.125, {'a': 0}, 'hold'], [5.21, {'a': 1}, 'hold'], [5.295, {'a': 0}, 'hold'], [3.0, {'rot': -10}, 'hold'], [3.14, {'rot': 12}, 'out'], [3.4, {'rot': -5}, 'io'], [3.9, {'rot': 7}, 'io'], [4.4, {'rot': -6}, 'io'], [4.8, {'rot': 5}, 'io'], [5.08, {'rot': 3}, 'hold'], [5.34, {'rot': -20}, 'in']]},
         {'id': 'windR2', 'z': -5, 'sprite': 'villa_eject_curtain_wind2.png', 'pivot': [0.78615, 0.98432], 's': 1.78545, 'x': 3.35, 'y': 2.62, 'sx': -1, 'keys': [[0, {'a': 0}, 'hold'], [3.085, {'a': 1}, 'hold'], [3.17, {'a': 0}, 'hold'], [3.425, {'a': 1}, 'hold'], [3.51, {'a': 0}, 'hold'], [3.765, {'a': 1}, 'hold'], [3.85, {'a': 0}, 'hold'], [4.105, {'a': 1}, 'hold'], [4.19, {'a': 0}, 'hold'], [4.445, {'a': 1}, 'hold'], [4.53, {'a': 0}, 'hold'], [4.785, {'a': 1}, 'hold'], [4.87, {'a': 0}, 'hold'], [5.125, {'a': 1}, 'hold'], [5.21, {'a': 0}, 'hold'], [3.0, {'rot': -10}, 'hold'], [3.14, {'rot': 12}, 'out'], [3.4, {'rot': -5}, 'io'], [3.9, {'rot': 7}, 'io'], [4.4, {'rot': -6}, 'io'], [4.8, {'rot': 5}, 'io'], [5.08, {'rot': 3}, 'hold'], [5.34, {'rot': -20}, 'in']]},
     ],
     'player': {'hide': 4.05, 'keys': [[0, {'x': -6.6, 'y': -0.75, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'flip': 1}, 'lin'], [2.0, {'x': -0.5}, 'out'], [2.3, {'sx': 1, 'sy': 1}, 'hold'], [2.38, {'sx': 0.88, 'sy': 1.16}, 'out'], [2.55, {'sx': 1, 'sy': 1}, 'io'], [2.95, {'x': -0.5, 'rot': 0}, 'hold'], [3.25, {'x': -0.1, 'rot': 28, 'sx': 1.1, 'sy': 0.95}, 'out'], [3.45, {'x': 0.2, 'y': -0.75, 'rot': 20, 's': 1, 'sx': 1.25, 'sy': 0.85}, 'in'], [4.0, {'x': 1.95, 'y': 1.25, 'rot': -520, 's': 0.09, 'sx': 1, 'sy': 1, 'arc': 0.6}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 2.0}, {'p': 'x', 'amp': 0.03, 'f': 12, 't0': 3.0, 't1': 3.4}]},
     'emitters': [
         {'sprite': 'villa_eject_streak.png', 'z': -70, 't0': 0, 't1': 6.6, 'rate': 55, 'area': [0.6, 2.5, 3.0, 2.6], 'vel': [-1.4, -9, -0.8, -7.5], 'life': [0.3, 0.42], 'size': [0.18, 0.3], 'tint': '#9fb4d8', 'a': 0.55, 'stretch': True, 'fade': [0.05, 0.1]},
         {'sprite': 'villa_eject_streak.png', 'z': 10, 't0': 3.0, 't1': 4.95, 'rate': 90, 'area': [1.2, 2.2, 3.0, 2.6], 'vel': [-7, -5, -4, -2.5], 'life': [0.35, 0.55], 'size': [0.2, 0.35], 'tint': '#b8c8e8', 'a': 0.5, 'stretch': True, 'fade': [0.05, 0.1]},
         {'sprite': 'villa_eject_leaf.png', 'z': 12, 't0': 3.0, 't1': 4.9, 'rate': 14, 'area': [1.4, -0.2, 2.6, 2.3], 'vel': [-7, -1.5, -3.5, 1.2], 'acc': [0, -1.5], 'drag': 0.8, 'life': [1.0, 1.8], 'size': [0.12, 0.24], 'spin': [-500, 500], 'tint': '#c08a4a', 'a': 0.9},
         {'sprite': 'villa_eject_mote.png', 'z': -59, 't0': 0, 't1': 3.0, 'rate': 6, 'area': [-4.0, 0.2, -2.6, 1.6], 'vel': [-0.05, 0.05, 0.05, 0.2], 'life': [2, 3.5], 'size': [0.04, 0.09], 'tint': '#ffd9a0', 'a': 0.7},
         {'sprite': 'villa_eject_puff.png', 'z': -57, 'burst': 3.1, 'n': 3, 'area': [-3.4, 0.6, -3.2, 0.8], 'vel': [-0.5, 0.3, 0.1, 0.8], 'life': [0.8, 1.3], 'size': [0.25, 0.4], 'grow': 0.9, 'tint': '#9a9aa6', 'a': 0.4},
         {'sprite': 'villa_eject_puff.png', 'z': 5, 'burst': 5.05, 'n': 10, 'area': [0.5, -0.4, 3.1, 2.4], 'vel': [-0.6, -0.3, 0.6, 0.3], 'drag': 2, 'life': [0.5, 0.9], 'size': [0.3, 0.6], 'tint': '#8a8a9c', 'a': 0.35},
     ],
     'events': [
         {'t': 0.3, 'sound': 'step', 'vol': 0.2},
         {'t': 0.7, 'sound': 'step', 'vol': 0.2},
         {'t': 1.1, 'sound': 'step', 'vol': 0.2},
         {'t': 1.5, 'sound': 'step', 'vol': 0.2},
         {'t': 1.9, 'sound': 'step', 'vol': 0.2},
         {'t': 2.3, 'flash': ['#dfe8ff', 0.6, 0.35]},
         {'t': 2.55, 'sound': 'thunder', 'vol': 0.8},
         {'t': 2.9, 'sound': 'slam', 'vol': 0.9},
         {'t': 2.9, 'shake': [0.4, 0.07]},
         {'t': 2.95, 'sound': 'rush', 'vol': 0.8},
         {'t': 3.3, 'sound': 'whoosh', 'vol': 0.6},
         {'t': 3.6, 'sound': 'whoosh', 'vol': 0.8},
         {'t': 4.3, 'flash': ['#dfe8ff', 0.7, 0.4]},
         {'t': 4.5, 'sound': 'thunder', 'vol': 0.9},
         {'t': 4.5, 'shake': [0.5, 0.05]},
         {'t': 5.05, 'sound': 'slam', 'vol': 0.9},
         {'t': 5.05, 'shake': [0.3, 0.06]},
         {'t': 5.75, 'flash': ['#cfd8ff', 0.25, 0.3]},
         {'t': 6.1, 'sound': 'thunder', 'vol': 0.3},
     ],
    },
    {
     'id': 'well',
     'map': 'villa',
     'title': 'Der alte Brunnen',
     'length': 6.4,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.06, 'x': 0.9, 'y': -0.2}, 'lin'], [2.4, {'z': 1.1, 'x': 0.5, 'y': -0.3}, 'io'], [3.6, {'z': 1.2, 'x': 0.2, 'y': -0.55}, 'out'], [4.8, {'z': 1.22, 'x': 0.1, 'y': -0.6}, 'io'], [6.4, {'z': 1.12, 'x': 0.2, 'y': -0.4}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'villa_eject_well_bg.jpg', 'z': -100},
         {'id': 'cloud1', 'sprite': 'villa_eject_cloud.png', 'z': -95, 'y': 2.3, 's': 2.8, 'a': 0.55, 'tint': '#8d97b0', 'keys': [[0, {'x': -4.8}, 'lin'], [6.4, {'x': -2.2}, 'lin']]},
         {'id': 'cloud2', 'sprite': 'villa_eject_cloud.png', 'z': -95, 'y': 1.6, 's': 2.2, 'a': 0.4, 'tint': '#6d7690', 'keys': [[0, {'x': 3.0}, 'lin'], [6.4, {'x': 4.6}, 'lin']]},
         {'id': 'mist1', 'sprite': 'villa_eject_mist.png', 'z': 20, 'x': -2.6, 'y': -2.2, 's': 2.6, 'a': 0.4, 'tint': '#aab4c8', 'wobble': [{'p': 'x', 'amp': 0.3, 'f': 0.12}]},
         {'id': 'mist2', 'sprite': 'villa_eject_mist.png', 'z': 20, 'x': 3.2, 'y': -2.5, 's': 3.0, 'a': 0.35, 'tint': '#aab4c8', 'wobble': [{'p': 'x', 'amp': 0.35, 'f': 0.1, 'ph': 2}]},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.5, 'sx': 1.1, 'sy': 0.22, 'tint': '#000000', 'a': 0.45, 's': 1.7969},
         {'id': 'moonglow', 'sprite': 'villa_eject_glow.png', 'z': -96, 'sx': 2.6, 'sy': 2.6, 'tint': '#c8d8f0', 'x': -3.3, 'y': 1.42, 'a': 0.22, 'flicker': {'amp': 0.25, 'f': 0.35}, 's': 1.7969},
         {'id': 'shaft', 'sprite': 'villa_eject_glow.png', 'z': -10, 'sx': 1.35, 'sy': 0.3, 'tint': '#000000', 'x': 0, 'y': -0.76, 'a': 0.85, 's': 1.7969},
         {'id': 'latglow', 'sprite': 'villa_eject_glow.png', 'z': -9, 'sx': 1.3, 'sy': 1.3, 'tint': '#ffc070', 'x': -0.93, 'y': 0.22, 'a': 0.3, 'flicker': {'amp': 0.3, 'f': 5.3}, 's': 1.7969},
         {'id': 'hausglow', 'sprite': 'villa_eject_glow.png', 'z': -96, 'sx': 3.0, 'sy': 1.5, 'tint': '#ffb060', 'x': 3.9, 'y': 0.95, 'a': 0.12, 'flicker': {'amp': 0.4, 'f': 0.6}, 's': 1.7969},
         {'id': 'bucket', 'z': -8, 'sprite': 'villa_eject_bucket.png', 'pivot': [0.50526, 0.9403], 's': 1.0, 'x': 0, 'keys': [[0, {'y': 0.06, 'a': 1}, 'hold'], [3.66, {'y': 0.06}, 'hold'], [3.72, {'y': 0.1}, 'out'], [3.9, {'y': -0.94}, 'in'], [3.91, {'a': 0}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 2.2, 'f': 0.6, 't0': 0, 't1': 3.0}, {'p': 'rot', 'amp': 6, 'f': 3.4, 't0': 3.0, 't1': 3.72}]},
         {'id': 'wellFront', 'z': 10, 'sprite': 'villa_eject_well_front.png', 'pivot': [0.5, 1], 's': 1.0, 'x': -0.0306, 'y': -0.6167},
         {'id': 'crank0', 'z': -11, 'sprite': 'villa_eject_crank0.png', 'pivot': [0.10256, 0.82143], 's': 1.0, 'x': 1.12, 'y': 0.24, 'keys': [[0, {'a': 1}, 'hold'], [3.746, {'a': 0}, 'hold'], [3.886, {'a': 1}, 'hold'], [3.932, {'a': 0}, 'hold'], [4.071, {'a': 1}, 'hold'], [4.118, {'a': 0}, 'hold'], [4.257, {'a': 1}, 'hold'], [4.304, {'a': 0}, 'hold'], [4.443, {'a': 1}, 'hold'], [4.489, {'a': 0}, 'hold'], [4.629, {'a': 1}, 'hold'], [4.675, {'a': 0}, 'hold'], [4.814, {'a': 1}, 'hold'], [4.861, {'a': 0}, 'hold'], [5.0, {'a': 1}, 'hold'], [5.12, {'a': 0}, 'hold'], [5.25, {'a': 1}, 'hold']]},
         {'id': 'crank1', 'z': -11, 'sprite': 'villa_eject_crank1.png', 'pivot': [0.1, 0.55882], 's': 1.0, 'x': 1.12, 'y': 0.24, 'keys': [[0, {'a': 0}, 'hold'], [3.746, {'a': 1}, 'hold'], [3.793, {'a': 0}, 'hold'], [3.932, {'a': 1}, 'hold'], [3.979, {'a': 0}, 'hold'], [4.118, {'a': 1}, 'hold'], [4.164, {'a': 0}, 'hold'], [4.304, {'a': 1}, 'hold'], [4.35, {'a': 0}, 'hold'], [4.489, {'a': 1}, 'hold'], [4.536, {'a': 0}, 'hold'], [4.675, {'a': 1}, 'hold'], [4.721, {'a': 0}, 'hold'], [4.861, {'a': 1}, 'hold'], [4.907, {'a': 0}, 'hold'], [5.12, {'a': 1}, 'hold'], [5.25, {'a': 0}, 'hold']]},
         {'id': 'crank2', 'z': -11, 'sprite': 'villa_eject_crank2.png', 'pivot': [0.10256, 0.17647], 's': 1.0, 'x': 1.12, 'y': 0.24, 'keys': [[0, {'a': 0}, 'hold'], [3.793, {'a': 1}, 'hold'], [3.839, {'a': 0}, 'hold'], [3.979, {'a': 1}, 'hold'], [4.025, {'a': 0}, 'hold'], [4.164, {'a': 1}, 'hold'], [4.211, {'a': 0}, 'hold'], [4.35, {'a': 1}, 'hold'], [4.396, {'a': 0}, 'hold'], [4.536, {'a': 1}, 'hold'], [4.582, {'a': 0}, 'hold'], [4.721, {'a': 1}, 'hold'], [4.768, {'a': 0}, 'hold'], [4.907, {'a': 1}, 'hold'], [4.954, {'a': 0}, 'hold']]},
         {'id': 'crank3', 'z': -11, 'sprite': 'villa_eject_crank3.png', 'pivot': [0.1039, 0.44118], 's': 1.0, 'x': 1.12, 'y': 0.24, 'keys': [[0, {'a': 0}, 'hold'], [3.839, {'a': 1}, 'hold'], [3.886, {'a': 0}, 'hold'], [4.025, {'a': 1}, 'hold'], [4.071, {'a': 0}, 'hold'], [4.211, {'a': 1}, 'hold'], [4.257, {'a': 0}, 'hold'], [4.396, {'a': 1}, 'hold'], [4.443, {'a': 0}, 'hold'], [4.582, {'a': 1}, 'hold'], [4.629, {'a': 0}, 'hold'], [4.768, {'a': 1}, 'hold'], [4.814, {'a': 0}, 'hold'], [4.954, {'a': 1}, 'hold'], [5.0, {'a': 0}, 'hold']]},
     ],
     'player': {'hide': 4.05, 'keys': [[0, {'x': 6.6, 'y': -0.95, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'flip': -1}, 'lin'], [2.0, {'x': 1.62}, 'out'], [2.4, {'x': 1.62, 'rot': 0, 'sx': 1, 'sy': 1}, 'hold'], [2.8, {'x': 1.46, 'rot': 18, 'sx': 1.04, 'sy': 0.98, 'y': -0.92}, 'io'], [3.2, {'x': 1.16, 'rot': 40, 'sx': 1.08, 'sy': 0.96, 'y': -0.56}, 'out'], [3.5, {'x': 0.66, 'y': -0.26, 'rot': 62, 's': 1}, 'in'], [4.0, {'x': 0.05, 'y': -1.16, 'rot': 200, 's': 0.38}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 2.0}, {'p': 'rot', 'amp': 3, 'f': 9, 't0': 3.15, 't1': 3.5}]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -50, 't0': 0, 't1': 6.4, 'rate': 5, 'area': [-5, -1.5, 5, 1.5], 'vel': [-0.08, -0.04, 0.08, 0.08], 'life': [3, 5], 'size': [0.03, 0.06], 'tint': '#c8d4ea', 'a': 0.5},
         {'sprite': 'villa_eject_droplet.png', 'z': 12, 'burst': 4.75, 'n': 7, 'area': [-0.35, -0.8, 0.35, -0.72], 'vel': [-0.8, 1.2, 0.8, 2.4], 'acc': [0, -10], 'life': [0.4, 0.7], 'size': [0.05, 0.1], 'tint': '#c0d4f0', 'a': 0.8, 'stretch': True},
         {'sprite': 'villa_eject_puff.png', 'z': 11, 't0': 4.7, 't1': 6.0, 'rate': 6, 'area': [-0.5, -1.0, 0.5, -0.85], 'vel': [-0.2, 0.35, 0.2, 0.7], 'drag': 1.2, 'life': [1.2, 2.0], 'size': [0.35, 0.6], 'grow': 0.6, 'tint': '#c4d4ea', 'a': 0.3},
         {'sprite': 'villa_eject_leaf.png', 'z': -7, 'burst': 3.62, 'n': 5, 'area': [-0.2, -0.75, 0.9, -0.6], 'vel': [-1.0, 0.8, 1.2, 1.9], 'acc': [0, -5], 'life': [0.7, 1.2], 'size': [0.12, 0.2], 'spin': [-400, 400], 'tint': '#d9752e', 'a': 0.95},
         {'sprite': 'villa_eject_leaf.png', 'z': 11, 't0': 0, 't1': 6.4, 'rate': 1.2, 'area': [-4, 2.2, 5, 2.8], 'vel': [-0.7, -0.7, -0.2, -0.35], 'life': [4, 6], 'size': [0.13, 0.2], 'spin': [-120, 120], 'tint': '#d98a3e', 'a': 0.9},
     ],
     'events': [
         {'t': 0.3, 'sound': 'step', 'vol': 0.18},
         {'t': 0.7, 'sound': 'step', 'vol': 0.18},
         {'t': 1.1, 'sound': 'step', 'vol': 0.18},
         {'t': 1.5, 'sound': 'step', 'vol': 0.18},
         {'t': 1.9, 'sound': 'step', 'vol': 0.18},
         {'t': 2.8, 'sound': 'creak', 'vol': 0.4},
         {'t': 3.2, 'sound': 'creak', 'vol': 0.7},
         {'t': 3.45, 'sound': 'twig', 'vol': 0.5},
         {'t': 3.55, 'sound': 'whoosh', 'vol': 0.5},
         {'t': 3.75, 'sound': 'grind', 'vol': 0.5},
         {'t': 4.4, 'sound': 'grind', 'vol': 0.3},
         {'t': 4.72, 'sound': 'splash', 'vol': 0.4},
         {'t': 5.1, 'sound': 'clack', 'vol': 0.7},
         {'t': 5.5, 'sound': 'owl', 'vol': 0.5},
     ],
    },
    {
     'id': 'seance',
     'map': 'villa',
     'title': 'Die Kristallkugel',
     'length': 6.8,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.06, 'x': -0.8, 'y': -0.3}, 'lin'], [2.4, {'z': 1.1, 'x': -0.2, 'y': -0.3}, 'io'], [3.9, {'z': 1.22, 'x': 0.7, 'y': -0.25}, 'out'], [4.6, {'z': 1.2, 'x': 0.6, 'y': -0.2}, 'io'], [6.8, {'z': 1.1, 'x': 0.3, 'y': -0.1}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'villa_eject_seance_bg.jpg', 'z': -100},
         {'id': 'core', 'sprite': 'villa_eject_glow.png', 'z': -3, 'x': 1.05, 'y': -0.08, 's': 1.4375, 'tint': '#ffffff', 'keys': [[0, {'a': 0}, 'hold'], [3.9, {'a': 0}, 'hold'], [4.0, {'a': 1}, 'out'], [4.5, {'a': 0.15}, 'io'], [6.8, {'a': 0.2}, 'io']], 'flicker': {'amp': 0.5, 'f': 7, 't0': 4.4, 't1': 6.8}},
         {'id': 'eyes', 'sprite': 'villa_eject_eyes.png', 'z': -90, 'x': -2.75, 'y': 1.105, 's': 0.6, 'tint': '#d8f0ff', 'keys': [[0, {'a': 0}, 'hold'], [5.5, {'a': 0}, 'hold'], [5.75, {'a': 0.95}, 'out']], 'flicker': {'amp': 0.25, 'f': 4, 't0': 5.8, 't1': 6.8}},
         {'id': 'eyeGlow', 'sprite': 'villa_eject_glow.png', 'z': -91, 'x': -2.75, 'y': 1.105, 'sx': 1.2, 'sy': 0.6, 'tint': '#a8d0ff', 'keys': [[0, {'a': 0}, 'hold'], [5.5, {'a': 0}, 'hold'], [5.8, {'a': 0.5}, 'out']], 's': 1.7969},
         {'id': 'dark', 'sprite': 'villa_eject_px.png', 'z': 25, 's': 100, 'tint': '#000000', 'keys': [[0, {'a': 0}, 'hold'], [5.1, {'a': 0}, 'hold'], [5.22, {'a': 0.3}, 'in']]},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.5, 'sx': 1.1, 'sy': 0.22, 'tint': '#000000', 'a': 0.45, 's': 1.7969},
         {'id': 'kg', 'z': -5, 'x': 1.05, 'y': -0.53, 'keys': [[0, {'s': 1}, 'hold'], [3.94, {'s': 1}, 'hold'], [4.0, {'s': 1.13}, 'out'], [4.14, {'s': 0.96}, 'io'], [4.28, {'s': 1.02}, 'io'], [4.4, {'s': 1}, 'io']], 'wobble': [{'p': 'x', 'amp': 0.014, 'f': 15, 't0': 2.8, 't1': 4.0}]},
         {'id': 'ball', 'z': -5, 'sprite': 'villa_eject_ball.png', 'pivot': [0.5, 0.0555], 's': 1.0, 'x': 0, 'y': 0, 'parent': 'kg'},
         {'id': 'ballLit', 'z': -4, 'sprite': 'villa_eject_ball_lit.png', 'pivot': [0.5, 0.0555], 's': 1.0, 'x': 0, 'y': 0, 'parent': 'kg', 'keys': [[0, {'a': 0}, 'hold'], [2.0, {'a': 0}, 'io'], [2.5, {'a': 0.35}, 'io'], [2.9, {'a': 1}, 'io'], [4.1, {'a': 1}, 'hold'], [4.8, {'a': 0.55}, 'io'], [5.5, {'a': 0.78}, 'io'], [6.2, {'a': 0.5}, 'io'], [6.8, {'a': 0.7}, 'io']]},
         {'id': 'ballGlow', 'sprite': 'villa_eject_glow.png', 'z': -7, 'sx': 2.6, 'sy': 2.6, 'tint': '#a070ff', 'x': 1.05, 'y': -0.08, 'keys': [[0, {'a': 0.1}, 'io'], [2.0, {'a': 0.1}, 'hold'], [2.9, {'a': 0.62}, 'io'], [3.95, {'a': 0.75}, 'hold'], [4.0, {'a': 1.0}, 'out'], [4.6, {'a': 0.38}, 'io'], [6.8, {'a': 0.42}, 'io']], 'flicker': {'amp': 0.4, 'f': 5, 't0': 2.4, 't1': 6.8}, 's': 1.7969},
         {'id': 'swirlB', 'sprite': 'villa_eject_swirl.png', 'z': -6, 'x': 1.05, 'y': -0.08, 'tint': '#a47aff', 'keys': [[0, {'a': 0, 's': 0.4, 'sx': -1, 'rot': 0}, 'hold'], [2.4, {'a': 0, 's': 0.4, 'rot': 0}, 'hold'], [3.0, {'a': 0.55, 's': 4.0}, 'out'], [4.0, {'rot': -560, 's': 3.4}, 'lin'], [4.05, {'a': 0}, 'hold']]},
         {'id': 'swirl', 'sprite': 'villa_eject_swirl.png', 'z': -3, 'x': 1.05, 'y': -0.08, 'tint': '#efe4ff', 'keys': [[0, {'a': 0, 's': 0.2, 'sx': -1, 'rot': 0}, 'hold'], [2.5, {'a': 0, 's': 0.2, 'rot': 0}, 'hold'], [3.0, {'a': 0.9, 's': 2.5}, 'out'], [4.0, {'rot': -1440, 's': 1.7}, 'lin'], [4.05, {'a': 0}, 'hold']]},
         {'id': 'chairL', 'z': -8, 'sprite': 'villa_eject_seance_chair.png', 'pivot': [0.52041, 0.05172], 's': 1.28105, 'keys': [[0, {'x': -0.66, 'y': -1.52, 'rot': 0}, 'hold'], [2.9, {'x': -0.66}, 'hold'], [3.9, {'x': -0.5}, 'io'], [4.0, {'x': -0.5, 'y': -1.52, 'rot': 0}, 'hold'], [4.1, {'rot': 16, 'y': -1.46}, 'out'], [4.34, {'rot': 86, 'y': -1.4, 'x': -0.86}, 'in'], [4.42, {'rot': 78, 'y': -1.34}, 'out'], [4.5, {'rot': 86, 'y': -1.4}, 'in']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 7, 't0': 2.7, 't1': 3.3}, {'p': 'rot', 'amp': 3.6, 'f': 9, 't0': 3.3, 't1': 4.0}]},
         {'id': 'chairR', 'z': -8, 'sprite': 'villa_eject_seance_chair.png', 'pivot': [0.52041, 0.05172], 's': 1.28105, 'sx': -1, 'keys': [[0, {'x': 2.66, 'y': -1.52, 'rot': 0}, 'hold'], [2.9, {'x': 2.66}, 'hold'], [3.9, {'x': 2.48}, 'io'], [4.0, {'x': 2.48, 'y': -1.52, 'rot': 0}, 'hold'], [4.1, {'x': 2.62, 'y': -1.32, 'rot': -9}, 'out'], [4.22, {'x': 2.72, 'y': -1.52, 'rot': -3}, 'in'], [4.3, {'rot': 2}, 'out'], [4.38, {'rot': 0}, 'io']], 'wobble': [{'p': 'rot', 'amp': 1.5, 'f': 6.3, 't0': 2.8, 't1': 3.4, 'ph': 1}, {'p': 'rot', 'amp': 3.2, 'f': 8.4, 't0': 3.4, 't1': 4.0, 'ph': 1}]},
         {'id': 'feuerschein', 'sprite': 'villa_eject_glow.png', 'z': -62, 'sx': 3.6, 'sy': 2.6, 'tint': '#ff9a48', 'x': 4.28, 'y': -0.35, 'a': 0.24, 'flicker': {'amp': 0.32, 'f': 5.2}, 's': 1.7969},
         {'id': 'leuchterschein', 'sprite': 'villa_eject_glow.png', 'z': -62, 'sx': 3.0, 'sy': 2.8, 'tint': '#ffc274', 'x': -4.75, 'y': 1.15, 'keys': [[0, {'a': 0.34}, 'hold'], [4.18, {'a': 0.34}, 'hold'], [4.3, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 6}, 's': 1.7969},
         {'id': 'leuchterdunkel', 'sprite': 'villa_eject_glow.png', 'z': -63, 'sx': 6.2, 'sy': 5.6, 'tint': '#0a0614', 'x': -4.6, 'y': 1.0, 'keys': [[0, {'a': 0}, 'hold'], [4.2, {'a': 0}, 'hold'], [4.36, {'a': 0.6}, 'out']], 's': 1.7969},
         {'id': 'bodendunkel', 'sprite': 'villa_eject_glow.png', 'z': -63, 'sx': 2.8, 'sy': 3.4, 'tint': '#0a0614', 'x': -4.75, 'y': -2.4, 'keys': [[0, {'a': 0}, 'hold'], [4.2, {'a': 0}, 'hold'], [4.36, {'a': 0.62}, 'out']], 's': 1.7969},
         {'id': 'kamin0_0', 'sprite': 'villa_eject_flame.png', 'z': -61, 'x': 3.925, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 0.935, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.3, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 0}, {'p': 'sx', 'amp': 0.07, 'f': 4.1, 'ph': 0}, {'p': 'rot', 'amp': 3.5, 'f': 1.7, 'ph': 0}], 'a': 0.62},
         {'id': 'kamin0_1', 'sprite': 'villa_eject_flame1.png', 'z': -60, 'x': 3.925, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 0.935, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.45, 'ph': 2.09}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 1}, {'p': 'sx', 'amp': 0.07, 'f': 5.1, 'ph': 2}, {'p': 'rot', 'amp': 3.5, 'f': 2.1, 'ph': 1}], 'a': 0.62},
         {'id': 'kamin0_2', 'sprite': 'villa_eject_flame2.png', 'z': -59, 'x': 3.925, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 0.935, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.6, 'ph': 4.18}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'sx', 'amp': 0.07, 'f': 6.1, 'ph': 4}, {'p': 'rot', 'amp': 3.5, 'f': 2.5, 'ph': 2}], 'a': 0.62},
         {'id': 'kamin1_0', 'sprite': 'villa_eject_flame.png', 'z': -60, 'x': 4.205, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 1.43, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.3, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 0}, {'p': 'sx', 'amp': 0.07, 'f': 4.1, 'ph': 0}, {'p': 'rot', 'amp': 3.5, 'f': 1.7, 'ph': 0}], 'a': 0.62},
         {'id': 'kamin1_1', 'sprite': 'villa_eject_flame1.png', 'z': -59, 'x': 4.205, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 1.43, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.45, 'ph': 2.09}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 1}, {'p': 'sx', 'amp': 0.07, 'f': 5.1, 'ph': 2}, {'p': 'rot', 'amp': 3.5, 'f': 2.1, 'ph': 1}], 'a': 0.62},
         {'id': 'kamin1_2', 'sprite': 'villa_eject_flame2.png', 'z': -58, 'x': 4.205, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 1.43, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.6, 'ph': 4.18}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'sx', 'amp': 0.07, 'f': 6.1, 'ph': 4}, {'p': 'rot', 'amp': 3.5, 'f': 2.5, 'ph': 2}], 'a': 0.62},
         {'id': 'kamin2_0', 'sprite': 'villa_eject_flame.png', 'z': -61, 'x': 4.505, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 1.265, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.3, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 0}, {'p': 'sx', 'amp': 0.07, 'f': 4.1, 'ph': 0}, {'p': 'rot', 'amp': 3.5, 'f': 1.7, 'ph': 0}], 'a': 0.62},
         {'id': 'kamin2_1', 'sprite': 'villa_eject_flame1.png', 'z': -60, 'x': 4.505, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 1.265, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.45, 'ph': 2.09}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 1}, {'p': 'sx', 'amp': 0.07, 'f': 5.1, 'ph': 2}, {'p': 'rot', 'amp': 3.5, 'f': 2.1, 'ph': 1}], 'a': 0.62},
         {'id': 'kamin2_2', 'sprite': 'villa_eject_flame2.png', 'z': -59, 'x': 4.505, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 1.265, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.6, 'ph': 4.18}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'sx', 'amp': 0.07, 'f': 6.1, 'ph': 4}, {'p': 'rot', 'amp': 3.5, 'f': 2.5, 'ph': 2}], 'a': 0.62},
         {'id': 'kamin3_0', 'sprite': 'villa_eject_flame.png', 'z': -60, 'x': 4.725, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 0.825, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.3, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 0}, {'p': 'sx', 'amp': 0.07, 'f': 4.1, 'ph': 0}, {'p': 'rot', 'amp': 3.5, 'f': 1.7, 'ph': 0}], 'a': 0.62},
         {'id': 'kamin3_1', 'sprite': 'villa_eject_flame1.png', 'z': -59, 'x': 4.725, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 0.825, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.45, 'ph': 2.09}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 1}, {'p': 'sx', 'amp': 0.07, 'f': 5.1, 'ph': 2}, {'p': 'rot', 'amp': 3.5, 'f': 2.1, 'ph': 1}], 'a': 0.62},
         {'id': 'kamin3_2', 'sprite': 'villa_eject_flame2.png', 'z': -58, 'x': 4.725, 'y': -0.72, 'pivot': [0.5, 0.05], 's': 0.825, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.6, 'ph': 4.18}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'sx', 'amp': 0.07, 'f': 6.1, 'ph': 4}, {'p': 'rot', 'amp': 3.5, 'f': 2.5, 'ph': 2}], 'a': 0.62},
         {'id': 'leuchter0', 'sprite': 'villa_eject_candlelight.png', 'z': -57, 'x': -5.071, 'y': 0.962, 'pivot': [0.5, 0.03], 's': 0.42, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 6.1, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 8.3, 'ph': 0.0}, {'p': 'rot', 'amp': 5, 'f': 2.7, 'ph': 0.0}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.7, 't1': 4.2, 'ph': 0.0}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.1, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.17, {'sx': 1.6, 'sy': 0.4}, 'out'], [4.23, {'sx': 0.7, 'sy': 1.15}, 'out'], [4.24, {'a': 0}, 'hold']]},
         {'id': 'leuchter1', 'sprite': 'villa_eject_candlelight.png', 'z': -57, 'x': -4.75, 'y': 1.101, 'pivot': [0.5, 0.03], 's': 0.42, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 6.8, 'ph': 0.7}, {'p': 'sy', 'amp': 0.1, 'f': 7.6, 'ph': 1.4}, {'p': 'rot', 'amp': 5, 'f': 2.91, 'ph': 0.7}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.73, 't1': 4.23, 'ph': 0.7}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.13, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.2, {'sx': 1.6, 'sy': 0.4}, 'out'], [4.26, {'sx': 0.7, 'sy': 1.15}, 'out'], [4.27, {'a': 0}, 'hold']]},
         {'id': 'leuchter2', 'sprite': 'villa_eject_candlelight.png', 'z': -57, 'x': -4.447, 'y': 0.962, 'pivot': [0.5, 0.03], 's': 0.42, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 7.5, 'ph': 1.4}, {'p': 'sy', 'amp': 0.1, 'f': 6.9, 'ph': 2.8}, {'p': 'rot', 'amp': 5, 'f': 3.12, 'ph': 1.4}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.76, 't1': 4.26, 'ph': 1.4}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.16, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.23, {'sx': 1.6, 'sy': 0.4}, 'out'], [4.29, {'sx': 0.7, 'sy': 1.15}, 'out'], [4.3, {'a': 0}, 'hold']]},
         {'id': 'flamme0', 'sprite': 'villa_eject_candlelight.png', 'z': -3, 'x': -0.12, 'y': -0.05, 'pivot': [0.5, 0.03], 's': 0.46, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 6.1, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 8.3, 'ph': 0.0}, {'p': 'rot', 'amp': 5, 'f': 2.7, 'ph': 0.0}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.9, 't1': 4.4, 'ph': 0.0}, {'p': 'rot', 'amp': 16, 'f': 9, 't0': 2.6, 't1': 4.0, 'ph': 0}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.3, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.37, {'sx': 1.6, 'sy': 0.4}, 'out'], [4.43, {'sx': 0.7, 'sy': 1.15}, 'out'], [4.44, {'a': 0}, 'hold']]},
         {'id': 'kerzschein0', 'sprite': 'villa_eject_glow.png', 'z': -8, 'sx': 1.7, 'sy': 1.7, 'tint': '#ffc274', 'x': -0.12, 'y': 0.05, 'keys': [[0, {'a': 0.34}, 'hold'], [4.4, {'a': 0.34}, 'hold'], [4.52, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 6}, 's': 1.7969},
         {'id': 'flamme1', 'sprite': 'villa_eject_candlelight.png', 'z': -3, 'x': 0.34, 'y': 0.095, 'pivot': [0.5, 0.03], 's': 0.46, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 7.0, 'ph': 0.9}, {'p': 'sy', 'amp': 0.1, 'f': 7.4, 'ph': 1.8}, {'p': 'rot', 'amp': 5, 'f': 2.97, 'ph': 0.9}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 4.25, 't1': 4.75, 'ph': 0.9}, {'p': 'rot', 'amp': 16, 'f': 9, 't0': 2.6, 't1': 4.0, 'ph': 1}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.65, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.72, {'sx': 1.6, 'sy': 0.4}, 'out'], [4.78, {'sx': 0.7, 'sy': 1.15}, 'out'], [4.79, {'a': 0}, 'hold']]},
         {'id': 'kerzschein1', 'sprite': 'villa_eject_glow.png', 'z': -8, 'sx': 1.7, 'sy': 1.7, 'tint': '#ffc274', 'x': 0.34, 'y': 0.195, 'keys': [[0, {'a': 0.34}, 'hold'], [4.75, {'a': 0.34}, 'hold'], [4.87, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 7}, 's': 1.7969},
         {'id': 'flamme2', 'sprite': 'villa_eject_candlelight.png', 'z': -3, 'x': 1.95, 'y': -0.11, 'pivot': [0.5, 0.03], 's': 0.46, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 7.9, 'ph': 1.8}, {'p': 'sy', 'amp': 0.1, 'f': 6.5, 'ph': 3.6}, {'p': 'rot', 'amp': 5, 'f': 3.24, 'ph': 1.8}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 4.6, 't1': 5.1, 'ph': 1.8}, {'p': 'rot', 'amp': 16, 'f': 9, 't0': 2.6, 't1': 4.0, 'ph': 2}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [5.0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [5.07, {'sx': 1.6, 'sy': 0.4}, 'out'], [5.13, {'sx': 0.7, 'sy': 1.15}, 'out'], [5.14, {'a': 0}, 'hold']]},
         {'id': 'kerzschein2', 'sprite': 'villa_eject_glow.png', 'z': -8, 'sx': 1.7, 'sy': 1.7, 'tint': '#ffc274', 'x': 1.95, 'y': -0.01, 'keys': [[0, {'a': 0.34}, 'hold'], [5.1, {'a': 0.34}, 'hold'], [5.22, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 8}, 's': 1.7969},
     ],
     'player': {'hide': 4.0, 'keys': [[0, {'x': -6.6, 'y': -0.75, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'flip': 1}, 'lin'], [1.9, {'x': -1.5}, 'out'], [2.9, {'x': -1.5, 'rot': 0, 'sx': 1, 'sy': 1}, 'hold'], [3.15, {'x': -1.3, 'rot': -12, 'sx': 0.9, 'sy': 1.1}, 'out'], [3.4, {'x': -0.9, 'y': -0.75, 'rot': -30, 's': 1, 'sx': 0.7, 'sy': 1.35}, 'in'], [3.58, {'x': -0.1, 'y': 0.5, 's': 0.84, 'rot': -150, 'sx': 0.75, 'sy': 1.3}, 'lin'], [3.72, {'x': 1.3, 'y': 1.02, 's': 0.62, 'rot': -420}, 'lin'], [3.82, {'x': 1.98, 'y': 0.1, 's': 0.44, 'rot': -660}, 'lin'], [3.9, {'x': 1.2, 'y': -0.55, 's': 0.3, 'rot': -860}, 'lin'], [3.96, {'x': 0.72, 'y': -0.08, 's': 0.17, 'rot': -1010}, 'lin'], [4.0, {'x': 1.05, 'y': -0.08, 'rot': -1100, 's': 0.05, 'sx': 0.6, 'sy': 1.5}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 1.9}, {'p': 'x', 'amp': 0.03, 'f': 11, 't0': 2.8, 't1': 3.3}]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -7, 't0': 2.6, 't1': 4.0, 'rate': 40, 'area': [-2.2, -1.4, 2.2, 1.2], 'vel': [0, 0, 0, 0], 'drag': 0, 'life': [0.5, 0.9], 'size': [0.04, 0.1], 'tint': '#c8b0ff', 'a': 0.8},
         {'sprite': 'villa_eject_streak.png', 'z': -2, 't0': 2.9, 't1': 4.0, 'rate': 45, 'area': [-3.5, -1.6, 3.5, 1.4], 'vel': [0, 0, 0, 0], 'life': [0.3, 0.5], 'size': [0.25, 0.45], 'tint': '#c8b0ff', 'a': 0.45, 'stretch': True},
         {'sprite': 'villa_eject_mote.png', 'z': 2, 'burst': 4.0, 'n': 30, 'area': [0.85, -0.28, 1.25, 0.12], 'vel': [-2.5, -2.5, 2.5, 2.5], 'drag': 2.5, 'life': [0.5, 0.9], 'size': [0.06, 0.14], 'tint': '#e8dcff', 'a': 0.9},
         {'sprite': 'villa_eject_puff.png', 'z': -2, 'burst': 4.5, 'n': 3, 'area': [-0.17, 0.0, -0.07, 0.07], 'vel': [-0.15, 0.3, 0.15, 0.7], 'life': [0.9, 1.4], 'size': [0.2, 0.35], 'grow': 0.8, 'tint': '#b8b4cc', 'a': 0.4},
         {'sprite': 'villa_eject_puff.png', 'z': -2, 'burst': 4.85, 'n': 3, 'area': [0.29, 0.145, 0.39, 0.215], 'vel': [-0.15, 0.3, 0.15, 0.7], 'life': [0.9, 1.4], 'size': [0.2, 0.35], 'grow': 0.8, 'tint': '#b8b4cc', 'a': 0.4},
         {'sprite': 'villa_eject_puff.png', 'z': -2, 'burst': 5.2, 'n': 3, 'area': [1.9, -0.06, 2.0, 0.01], 'vel': [-0.15, 0.3, 0.15, 0.7], 'life': [0.9, 1.4], 'size': [0.2, 0.35], 'grow': 0.8, 'tint': '#b8b4cc', 'a': 0.4},
         {'sprite': 'villa_eject_card.png', 'z': 1, 't0': 2.95, 't1': 3.95, 'rate': 11, 'area': [0.1, -0.55, 1.9, -0.35], 'vel': [-1.7, 1.1, 1.7, 2.8], 'acc': [0, -3.4], 'drag': 0.4, 'life': [0.9, 1.6], 'size': [0.2, 0.28], 'spin': [-420, 420], 'tint': '#ffffff', 'a': 1},
         {'sprite': 'villa_eject_puff.png', 'z': -56, 'burst': 4.26, 'n': 4, 'area': [-5.0, 1.05, -4.5, 1.2], 'vel': [-0.15, 0.3, 0.15, 0.7], 'life': [0.9, 1.4], 'size': [0.2, 0.35], 'grow': 0.8, 'tint': '#b8b4cc', 'a': 0.4},
         {'sprite': 'villa_eject_mote.png', 'z': -55, 't0': 0, 't1': 6.8, 'rate': 7, 'area': [3.8, -0.6, 4.7, -0.4], 'vel': [-0.15, 0.5, 0.15, 1.1], 'life': [0.6, 1.1], 'size': [0.03, 0.06], 'tint': '#ffb060', 'a': 0.9},
     ],
     'events': [
         {'t': 0.3, 'sound': 'step', 'vol': 0.18},
         {'t': 0.68, 'sound': 'step', 'vol': 0.18},
         {'t': 1.05, 'sound': 'step', 'vol': 0.18},
         {'t': 1.43, 'sound': 'step', 'vol': 0.18},
         {'t': 1.8, 'sound': 'step', 'vol': 0.18},
         {'t': 2.1, 'sound': 'growl', 'vol': 0.35},
         {'t': 2.7, 'sound': 'chime', 'vol': 0.3},
         {'t': 2.9, 'sound': 'rush', 'vol': 0.6},
         {'t': 3.3, 'sound': 'growl', 'vol': 0.5},
         {'t': 3.5, 'sound': 'whoosh', 'vol': 0.7},
         {'t': 4.0, 'sound': 'zap', 'vol': 0.8},
         {'t': 4.0, 'flash': ['#b48cff', 0.7, 0.35]},
         {'t': 4.0, 'shake': [0.35, 0.07]},
         {'t': 4.1, 'sound': 'thud', 'vol': 0.4},
         {'t': 4.45, 'sound': 'whoosh', 'vol': 0.15},
         {'t': 4.8, 'sound': 'whoosh', 'vol': 0.15},
         {'t': 5.15, 'sound': 'whoosh', 'vol': 0.15},
         {'t': 5.7, 'sound': 'creak', 'vol': 0.45},
         {'t': 6.1, 'sound': 'chime', 'vol': 0.25},
     ],
    },
    {
     'id': 'cut',
     'map': 'villa',
     'title': 'CUT!',
     'length': 6.4,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.06, 'x': 0.8, 'y': -0.3}, 'lin'], [2.0, {'z': 1.1, 'x': 0.2, 'y': -0.3}, 'io'], [2.6, {'z': 1.14, 'x': 0.1, 'y': -0.1}, 'out'], [3.8, {'z': 1.1, 'x': 0.4, 'y': -0.3}, 'io'], [5.0, {'z': 1.08, 'x': 1.2, 'y': -0.3}, 'out'], [6.4, {'z': 1.08, 'x': 0.6, 'y': -0.3}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'villa_eject_set_bg.jpg', 'z': -100},
         {'id': 'rec', 'sprite': 'villa_eject_glow.png', 'z': -11, 'x': -3.309, 'y': 0.398, 's': 0.7547, 'tint': '#ff4040', 'a': 0.9, 'keys': [[0, {'a': 0.9}, 'io'], [5.3, {'a': 0.9}, 'hold'], [5.3, {'a': 0.9}, 'hold']], 'flicker': {'amp': 1.0, 'f': 2.5, 't0': 5.3, 't1': 6.4}},
         {'id': 'rig', 'keys': [[0, {'x': 0, 'y': 0}, 'hold'], [4.6, {'x': 0, 'y': 0}, 'hold'], [5.0, {'x': 13}, 'in']], 'z': 0},
         {'id': 'clap', 'keys': [[0, {'x': -0.3, 'y': 6.0}, 'hold'], [2.2, {'x': -0.3, 'y': 6.0}, 'hold'], [2.6, {'y': -0.3}, 'out'], [2.9, {'y': -0.3}, 'hold'], [2.93, {'y': -0.38}, 'out'], [3.05, {'y': -0.3}, 'in'], [3.4, {'y': -0.3}, 'hold'], [3.8, {'y': 6.0}, 'in']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 2.2, 't0': 2.55, 't1': 2.85}], 'z': 0},
         {'id': 'dark', 'sprite': 'villa_eject_px.png', 'z': 35, 's': 100, 'tint': '#000000', 'keys': [[0, {'a': 0}, 'hold'], [5.25, {'a': 0}, 'hold'], [5.37, {'a': 0.42}, 'in']]},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.5, 'sx': 1.1, 'sy': 0.22, 'tint': '#000000', 'a': 0.5, 's': 1.7969},
         {'id': 'cone', 'sprite': 'villa_eject_cone.png', 'z': -9, 'x': 3.548, 'y': 1.118, 'pivot': [0, 0.5], 'rot': 213.7, 's': 3.0, 'sy': 0.92, 'tint': '#ffe7bb', 'keys': [[0, {'a': 0.46}, 'hold'], [5.15, {'a': 0.46}, 'hold'], [5.2, {'a': 0.85}, 'out'], [5.3, {'a': 0}, 'hold']], 'flicker': {'amp': 0.9, 'f': 9, 't0': 4.85, 't1': 5.2}},
         {'id': 'linse', 'sprite': 'villa_eject_glow.png', 'z': -8, 'sx': 0.62, 'sy': 0.62, 'tint': '#fff2cc', 'x': 3.598, 'y': 1.148, 'keys': [[0, {'a': 1.0}, 'hold'], [5.15, {'a': 1.0}, 'hold'], [5.2, {'a': 1.2}, 'out'], [5.3, {'a': 0}, 'hold']], 'flicker': {'amp': 0.9, 'f': 9, 't0': 4.85, 't1': 5.2}, 's': 1.7969},
         {'id': 'lampGlow', 'sprite': 'villa_eject_glow.png', 'z': -7, 'sx': 1.9, 'sy': 1.9, 'tint': '#ffd890', 'x': 3.598, 'y': 1.148, 'keys': [[0, {'a': 0.55}, 'hold'], [5.15, {'a': 0.55}, 'hold'], [5.2, {'a': 1.1}, 'out'], [5.3, {'a': 0}, 'hold']], 'flicker': {'amp': 0.9, 'f': 9, 't0': 4.85, 't1': 5.2}, 's': 1.7969},
         {'id': 'pool', 'sprite': 'villa_eject_glow.png', 'z': -40, 'sx': 2.7, 'sy': 0.62, 'tint': '#ffe0b0', 'x': 0.3, 'y': -1.24, 'keys': [[0, {'a': 0.26}, 'hold'], [5.15, {'a': 0.26}, 'hold'], [5.2, {'a': 0.5}, 'out'], [5.3, {'a': 0}, 'hold']], 'flicker': {'amp': 0.9, 'f': 9, 't0': 4.85, 't1': 5.2}, 's': 1.7969},
         {'id': 'aus1', 'sprite': 'villa_eject_glow.png', 'z': -41, 'sx': 7.0, 'sy': 3.6, 'tint': '#0a0614', 'x': 0.3, 'y': -1.1, 'keys': [[0, {'a': 0}, 'hold'], [5.22, {'a': 0}, 'hold'], [5.32, {'a': 0.62}, 'out']], 's': 1.7969},
         {'id': 'aus2', 'sprite': 'villa_eject_glow.png', 'z': -41, 'sx': 3.4, 'sy': 3.4, 'tint': '#0a0614', 'x': 3.398, 'y': 0.948, 'keys': [[0, {'a': 0}, 'hold'], [5.22, {'a': 0}, 'hold'], [5.32, {'a': 0.42}, 'out']], 's': 1.7969},
         {'id': 'hookBack', 'z': -2, 'sprite': 'villa_eject_hook_back.png', 'pivot': [0.10904, 0.20513], 's': 1.25053, 'parent': 'rig', 'keys': [[0, {'x': 11, 'y': 0.62, 'rot': 0}, 'hold'], [3.8, {'x': 11}, 'hold'], [4.14, {'x': 0.32, 'y': 0.66}, 'out'], [4.18, {'y': 0.66}, 'hold'], [4.3, {'y': -0.69}, 'in'], [4.36, {'y': -0.61}, 'out'], [4.42, {'y': -0.69}, 'in'], [4.6, {'x': 0.32, 'rot': 0}, 'hold'], [4.75, {'rot': 5}, 'out'], [5.0, {'rot': 2}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.04, 'f': 7, 't0': 3.8, 't1': 4.14}]},
         {'id': 'hook', 'z': 15, 'sprite': 'villa_eject_hook.png', 'pivot': [0.54202, 0.79747], 's': 1.25263, 'parent': 'rig', 'keys': [[0, {'x': 11, 'y': 0.62, 'rot': 0}, 'hold'], [3.8, {'x': 11}, 'hold'], [4.14, {'x': 0.32, 'y': 0.66}, 'out'], [4.18, {'y': 0.66}, 'hold'], [4.3, {'y': -0.69}, 'in'], [4.36, {'y': -0.61}, 'out'], [4.42, {'y': -0.69}, 'in'], [4.6, {'x': 0.32, 'rot': 0}, 'hold'], [4.75, {'rot': 5}, 'out'], [5.0, {'rot': 2}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.04, 'f': 7, 't0': 3.8, 't1': 4.14}]},
         {'id': 'clapBase', 'z': 30, 'sprite': 'villa_eject_clap_base.png', 'pivot': [0.49927, 0.5], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'clap'},
         {'id': 'clapTop', 'z': 31, 'sprite': 'villa_eject_clap_top.png', 'pivot': [0.00655, 0.06], 's': 1.25, 'x': -1.5, 'y': 1.1, 'parent': 'clap', 'keys': [[0, {'rot': 30}, 'hold'], [2.62, {'rot': 30}, 'hold'], [2.76, {'rot': 36}, 'out'], [2.9, {'rot': 0}, 'in'], [2.96, {'rot': 5}, 'out'], [3.03, {'rot': 0}, 'in']]},
         {'id': 'reel0', 'z': -11, 'sprite': 'villa_eject_reel.png', 'pivot': [0.50562, 0.5], 's': 0.855, 'x': -3.113, 'y': 0.728, 'keys': [[0, {'rot': 0}, 'lin'], [5.3, {'rot': -1500}, 'lin'], [5.9, {'rot': -1590}, 'out']]},
         {'id': 'reel1', 'z': -11, 'sprite': 'villa_eject_reel.png', 'pivot': [0.50562, 0.5], 's': 0.855, 'x': -2.708, 'y': 0.667, 'keys': [[0, {'rot': 40}, 'lin'], [5.3, {'rot': -1460}, 'lin'], [5.9, {'rot': -1550}, 'out']]},
     ],
     'player': {'parent': 'rig', 'hide': 5.05, 'keys': [[0, {'x': 6.8, 'y': -0.75, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'flip': -1}, 'lin'], [1.8, {'x': 0.3}, 'out'], [2.0, {'sx': 1, 'sy': 1}, 'hold'], [2.1, {'sx': 1.08, 'sy': 0.92}, 'out'], [2.25, {'sx': 0.95, 'sy': 1.08}, 'out'], [2.4, {'sx': 1, 'sy': 1}, 'io'], [2.9, {'sx': 1, 'sy': 1}, 'hold'], [2.96, {'sx': 1.1, 'sy': 0.86}, 'out'], [3.15, {'sx': 1, 'sy': 1}, 'io'], [4.3, {'rot': 0, 'sx': 1, 'sy': 1}, 'hold'], [4.4, {'rot': -12, 'sx': 1.1, 'sy': 0.92}, 'out'], [4.6, {'rot': -12}, 'hold'], [4.75, {'rot': -30, 'sx': 1.4, 'sy': 0.78}, 'out'], [5.0, {'rot': -45, 'sx': 1.6, 'sy': 0.7}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 1.8}, {'p': 'x', 'amp': 0.03, 'f': 12, 't0': 4.4, 't1': 4.6}]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -9, 't0': 0, 't1': 5.2, 'rate': 9, 'area': [0.0, -1.0, 3.198, 1.048], 'vel': [-0.05, -0.05, 0.05, 0.08], 'life': [2.5, 4], 'size': [0.04, 0.09], 'tint': '#ffe7bb', 'a': 0.6},
         {'sprite': 'villa_eject_puff.png', 'z': 32, 'burst': 2.9, 'n': 6, 'area': [-1.8, -1.2, 1.2, -1.0], 'vel': [-0.8, -0.1, 0.8, 0.5], 'drag': 2, 'life': [0.5, 0.9], 'size': [0.3, 0.5], 'tint': '#9a9aa6', 'a': 0.3},
         {'sprite': 'villa_eject_puff.png', 'z': 16, 'burst': 4.75, 'n': 8, 'area': [-0.2, -1.2, 0.6, -0.9], 'vel': [-1.5, 0, -0.3, 0.6], 'drag': 2, 'life': [0.5, 0.9], 'size': [0.3, 0.6], 'tint': '#8a8a96', 'a': 0.35},
         {'sprite': 'villa_eject_mote.png', 'z': -6, 'burst': 5.2, 'n': 24, 'area': [3.498, 1.028, 3.698, 1.268], 'vel': [-2, -2, 2, 1.5], 'acc': [0, -7], 'drag': 0.5, 'life': [0.5, 1.0], 'size': [0.06, 0.13], 'tint': '#ffe7bb', 'a': 0.9},
         {'sprite': 'villa_eject_puff.png', 'z': -6, 'burst': 5.25, 'n': 5, 'area': [3.498, 1.148, 3.698, 1.248], 'vel': [-0.2, 0.4, 0.2, 0.9], 'drag': 0.8, 'life': [1.0, 1.6], 'size': [0.22, 0.4], 'grow': 0.9, 'tint': '#c8c0cc', 'a': 0.45},
         {'sprite': 'villa_eject_px.png', 'z': 32, 'burst': 2.9, 'n': 14, 'area': [-1.6, 0.74, 1.0, 0.82], 'vel': [-2.2, 0.2, 2.2, 2.0], 'acc': [0, -6], 'drag': 0.8, 'life': [0.35, 0.7], 'size': [0.03, 0.06], 'spin': [-300, 300], 'tint': '#fff2d6', 'a': 0.95},
     ],
     'events': [
         {'t': 0.3, 'sound': 'step', 'vol': 0.18},
         {'t': 0.65, 'sound': 'step', 'vol': 0.18},
         {'t': 1.0, 'sound': 'step', 'vol': 0.18},
         {'t': 1.35, 'sound': 'step', 'vol': 0.18},
         {'t': 1.7, 'sound': 'step', 'vol': 0.18},
         {'t': 2.25, 'sound': 'whoosh', 'vol': 0.7},
         {'t': 2.6, 'sound': 'thud', 'vol': 0.3},
         {'t': 2.9, 'sound': 'clack', 'vol': 1.0},
         {'t': 2.9, 'shake': [0.25, 0.05]},
         {'t': 3.45, 'sound': 'whoosh', 'vol': 0.5},
         {'t': 3.85, 'sound': 'whoosh', 'vol': 0.6},
         {'t': 4.3, 'sound': 'thud', 'vol': 0.45},
         {'t': 4.4, 'sound': 'creak', 'vol': 0.3},
         {'t': 4.65, 'sound': 'whoosh', 'vol': 0.9},
         {'t': 4.65, 'shake': [0.3, 0.04]},
         {'t': 5.2, 'sound': 'pop', 'vol': 0.9},
         {'t': 5.2, 'flash': ['#fff2d6', 0.6, 0.2]},
         {'t': 5.25, 'sound': 'sizzle', 'vol': 0.3},
         {'t': 5.7, 'sound': 'click', 'vol': 0.35},
         {'t': 6.05, 'sound': 'click', 'vol': 0.3},
     ],
    },
    {
     'id': 'skip_midnight',
     'map': 'villa',
     'skip': True,
     'title': 'Mitternacht',
     'length': 6.4,
     'text': [1.0, 2.8],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.04, 'x': 0.2, 'y': -0.1}, 'lin'], [2.4, {'z': 1.14, 'x': 0, 'y': 0.3}, 'io'], [5.0, {'z': 1.2, 'x': 0, 'y': 0.4}, 'lin'], [6.4, {'z': 1.22, 'x': 0.1, 'y': 0.4}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'villa_eject_hall_bg.jpg', 'z': -100},
         {'id': 'winGlow', 'sprite': 'villa_eject_glow.png', 'z': -90, 'x': 4.18, 'y': 1.25, 'sx': 2.6, 'sy': 3.2, 'tint': '#aebfe6', 'keys': [[0, {'a': 0.12}, 'hold'], [5.15, {'a': 0.12}, 'hold'], [5.2, {'a': 0.9}, 'out'], [5.55, {'a': 0.12}, 'io']], 's': 1.7969},
         {'id': 'shadow', 'sprite': 'villa_eject_shadow.png', 'z': -16, 'y': 0.35, 's': 2.3, 'a': 0.0, 'keys': [[0, {'x': -6.5, 'a': 0}, 'hold'], [5.2, {'x': -6.5, 'a': 0}, 'hold'], [5.22, {'a': 0.6}, 'hold'], [5.55, {'x': 7}, 'lin'], [5.56, {'a': 0}, 'hold']]},
         {'id': 'dark', 'sprite': 'villa_eject_px.png', 'z': 20, 's': 100, 'tint': '#000000', 'keys': [[0, {'a': 0}, 'hold'], [4.15, {'a': 0}, 'hold'], [4.27, {'a': 0.35}, 'in']]},
         {'id': 'pend', 'z': -22, 'sprite': 'villa_eject_pendulum.png', 'pivot': [0.50877, 0.90052], 's': 1.04, 'x': 0, 'y': 0.64, 'wobble': [{'p': 'rot', 'amp': 10.5, 'f': 0.54054, 't0': 0, 't1': 5.55}], 'keys': [[0, {'rot': 0}, 'hold'], [5.55, {'rot': 0}, 'hold'], [5.6, {'rot': -3.2}, 'out'], [5.7, {'rot': 1.6}, 'io'], [5.8, {'rot': -0.7}, 'io'], [5.9, {'rot': 0}, 'io']]},
         {'id': 'uhrtuer', 'z': -21, 'sprite': 'villa_eject_clock_door.png', 'pivot': [0.50643, 0.47015], 's': 1.0, 'x': 0, 'y': 0},
         {'id': 'handH', 'z': -20, 'sprite': 'villa_eject_hand_h.png', 'pivot': [0.5, 0.20339], 's': 1.0, 'x': 0, 'y': 1.12, 'keys': [[0, {'rot': 2.5}, 'lin'], [2.4, {'rot': 0}, 'lin']]},
         {'id': 'handM', 'z': -19, 'sprite': 'villa_eject_hand_m.png', 'pivot': [0.5, 0.2], 's': 1.0, 'x': 0, 'y': 1.12, 'keys': [[0, {'rot': 30}, 'lin'], [2.36, {'rot': 1.5}, 'lin'], [2.42, {'rot': -1.2}, 'in'], [2.5, {'rot': 0}, 'out'], [2.5, {'rot': 0}, 'hold'], [2.54, {'rot': 1.6}, 'out'], [2.62, {'rot': -1.0}, 'io'], [2.7, {'rot': 0}, 'io'], [3.0, {'rot': 0}, 'hold'], [3.04, {'rot': 1.6}, 'out'], [3.12, {'rot': -1.0}, 'io'], [3.2, {'rot': 0}, 'io'], [3.5, {'rot': 0}, 'hold'], [3.54, {'rot': 1.6}, 'out'], [3.62, {'rot': -1.0}, 'io'], [3.7, {'rot': 0}, 'io'], [4.0, {'rot': 0}, 'hold'], [4.04, {'rot': 1.6}, 'out'], [4.12, {'rot': -1.0}, 'io'], [4.2, {'rot': 0}, 'io'], [4.5, {'rot': 0}, 'hold'], [4.54, {'rot': 1.6}, 'out'], [4.62, {'rot': -1.0}, 'io'], [4.7, {'rot': 0}, 'io'], [5.0, {'rot': 0}, 'hold'], [5.04, {'rot': 1.6}, 'out'], [5.12, {'rot': -1.0}, 'io'], [5.2, {'rot': 0}, 'io']]},
         {'id': 'faceGlow', 'sprite': 'villa_eject_glow.png', 'z': -18, 'sx': 1.35, 'sy': 1.35, 'tint': '#ffe6b0', 'x': 0, 'y': 1.12, 'keys': [[0, {'a': 0.12}, 'hold'], [2.5, {'a': 0.12}, 'hold'], [2.53, {'a': 0.62}, 'out'], [2.9, {'a': 0.12}, 'io'], [3.0, {'a': 0.12}, 'hold'], [3.03, {'a': 0.62}, 'out'], [3.4, {'a': 0.12}, 'io'], [3.5, {'a': 0.12}, 'hold'], [3.53, {'a': 0.62}, 'out'], [3.9, {'a': 0.12}, 'io'], [4.0, {'a': 0.12}, 'hold'], [4.03, {'a': 0.62}, 'out'], [4.4, {'a': 0.12}, 'io'], [4.5, {'a': 0.12}, 'hold'], [4.53, {'a': 0.62}, 'out'], [4.9, {'a': 0.12}, 'io'], [5.0, {'a': 0.12}, 'hold'], [5.03, {'a': 0.62}, 'out'], [5.4, {'a': 0.12}, 'io']], 's': 1.7969},
         {'id': 'moonGlow', 'sprite': 'villa_eject_glow.png', 'z': -17, 'sx': 1.0, 'sy': 1.0, 'tint': '#fff0c0', 'x': 0, 'y': 1.8, 'keys': [[0, {'a': 0.1}, 'hold'], [2.5, {'a': 0.1}, 'hold'], [2.53, {'a': 0.8}, 'out'], [2.9, {'a': 0.1}, 'io'], [3.0, {'a': 0.1}, 'hold'], [3.03, {'a': 0.8}, 'out'], [3.4, {'a': 0.1}, 'io'], [3.5, {'a': 0.1}, 'hold'], [3.53, {'a': 0.8}, 'out'], [3.9, {'a': 0.1}, 'io'], [4.0, {'a': 0.1}, 'hold'], [4.03, {'a': 0.8}, 'out'], [4.4, {'a': 0.1}, 'io'], [4.5, {'a': 0.1}, 'hold'], [4.53, {'a': 0.8}, 'out'], [4.9, {'a': 0.1}, 'io'], [5.0, {'a': 0.1}, 'hold'], [5.03, {'a': 0.8}, 'out'], [5.4, {'a': 0.1}, 'io']], 's': 1.7969},
         {'id': 'cglow0', 'sprite': 'villa_eject_glow.png', 'z': -60, 'sx': 2.9, 'sy': 2.6, 'tint': '#ffc274', 'x': -2.6, 'y': 0.95, 'keys': [[0, {'a': 0.4}, 'hold'], [3.55, {'a': 0.4}, 'hold'], [3.77, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 5.5}, 's': 1.7969},
         {'id': 'dunkelW0', 'sprite': 'villa_eject_glow.png', 'z': -61, 'sx': 6.2, 'sy': 6.0, 'tint': '#0a0614', 'x': -2.6, 'y': 1.05, 'keys': [[0, {'a': 0}, 'hold'], [3.59, {'a': 0}, 'hold'], [3.81, {'a': 0.56}, 'out']], 's': 1.7969},
         {'id': 'dunkelB0', 'sprite': 'villa_eject_glow.png', 'z': -61, 'sx': 3.2, 'sy': 3.2, 'tint': '#0a0614', 'x': -2.6, 'y': -2.25, 'keys': [[0, {'a': 0}, 'hold'], [3.59, {'a': 0}, 'hold'], [3.81, {'a': 0.62}, 'out']], 's': 1.7969},
         {'id': 'flame00', 'sprite': 'villa_eject_candlelight.png', 'z': -55, 'x': -2.943, 'y': 0.686, 'pivot': [0.5, 0.03], 's': 0.4, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 6.1, 'ph': 0}, {'p': 'sy', 'amp': 0.1, 'f': 8.3, 'ph': 0}, {'p': 'rot', 'amp': 5, 'f': 2.7, 'ph': 0}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.05, 't1': 3.55, 'ph': 0}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [3.45, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [3.52, {'sx': 1.6, 'sy': 0.4}, 'out'], [3.58, {'sx': 0.7, 'sy': 1.15}, 'out'], [3.59, {'a': 0}, 'hold']]},
         {'id': 'flame01', 'sprite': 'villa_eject_candlelight.png', 'z': -55, 'x': -2.6, 'y': 0.829, 'pivot': [0.5, 0.03], 's': 0.46, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 7.1, 'ph': 1}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'rot', 'amp': 5, 'f': 3.0, 'ph': 1}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.1, 't1': 3.6, 'ph': 1}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [3.5, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [3.57, {'sx': 1.6, 'sy': 0.4}, 'out'], [3.63, {'sx': 0.7, 'sy': 1.15}, 'out'], [3.64, {'a': 0}, 'hold']]},
         {'id': 'flame02', 'sprite': 'villa_eject_candlelight.png', 'z': -55, 'x': -2.257, 'y': 0.686, 'pivot': [0.5, 0.03], 's': 0.4, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 8.1, 'ph': 2}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 4}, {'p': 'rot', 'amp': 5, 'f': 3.3, 'ph': 2}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.15, 't1': 3.65, 'ph': 2}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [3.55, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [3.62, {'sx': 1.6, 'sy': 0.4}, 'out'], [3.68, {'sx': 0.7, 'sy': 1.15}, 'out'], [3.69, {'a': 0}, 'hold']]},
         {'id': 'cglow1', 'sprite': 'villa_eject_glow.png', 'z': -60, 'sx': 2.9, 'sy': 2.6, 'tint': '#ffc274', 'x': 2.6, 'y': 0.95, 'keys': [[0, {'a': 0.4}, 'hold'], [4.05, {'a': 0.4}, 'hold'], [4.27, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 6.5}, 's': 1.7969},
         {'id': 'dunkelW1', 'sprite': 'villa_eject_glow.png', 'z': -61, 'sx': 6.2, 'sy': 6.0, 'tint': '#0a0614', 'x': 2.6, 'y': 1.05, 'keys': [[0, {'a': 0}, 'hold'], [4.09, {'a': 0}, 'hold'], [4.31, {'a': 0.56}, 'out']], 's': 1.7969},
         {'id': 'dunkelB1', 'sprite': 'villa_eject_glow.png', 'z': -61, 'sx': 3.2, 'sy': 3.2, 'tint': '#0a0614', 'x': 2.6, 'y': -2.25, 'keys': [[0, {'a': 0}, 'hold'], [4.09, {'a': 0}, 'hold'], [4.31, {'a': 0.62}, 'out']], 's': 1.7969},
         {'id': 'flame10', 'sprite': 'villa_eject_candlelight.png', 'z': -55, 'x': 2.257, 'y': 0.686, 'pivot': [0.5, 0.03], 's': 0.4, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 9.1, 'ph': 3}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 6}, {'p': 'rot', 'amp': 5, 'f': 3.6, 'ph': 3}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.65, 't1': 4.15, 'ph': 3}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.05, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.12, {'sx': 1.6, 'sy': 0.4}, 'out'], [4.18, {'sx': 0.7, 'sy': 1.15}, 'out'], [4.19, {'a': 0}, 'hold']]},
         {'id': 'flame11', 'sprite': 'villa_eject_candlelight.png', 'z': -55, 'x': 2.6, 'y': 0.829, 'pivot': [0.5, 0.03], 's': 0.46, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 10.1, 'ph': 4}, {'p': 'sy', 'amp': 0.1, 'f': 4.3, 'ph': 8}, {'p': 'rot', 'amp': 5, 'f': 3.9, 'ph': 4}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.6, 't1': 4.1, 'ph': 4}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.07, {'sx': 1.6, 'sy': 0.4}, 'out'], [4.13, {'sx': 0.7, 'sy': 1.15}, 'out'], [4.14, {'a': 0}, 'hold']]},
         {'id': 'flame12', 'sprite': 'villa_eject_candlelight.png', 'z': -55, 'x': 2.943, 'y': 0.686, 'pivot': [0.5, 0.03], 's': 0.4, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 11.1, 'ph': 5}, {'p': 'sy', 'amp': 0.1, 'f': 3.3, 'ph': 10}, {'p': 'rot', 'amp': 5, 'f': 4.2, 'ph': 5}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 3.55, 't1': 4.05, 'ph': 5}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [3.95, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [4.02, {'sx': 1.6, 'sy': 0.4}, 'out'], [4.08, {'sx': 0.7, 'sy': 1.15}, 'out'], [4.09, {'a': 0}, 'hold']]},
         {'id': 'blitz', 'sprite': 'villa_eject_bolt.png', 'z': -92, 'x': 4.08, 'y': 1.55, 's': 0.74, 'rot': 6, 'keys': [[0, {'a': 0}, 'hold'], [5.18, {'a': 0}, 'hold'], [5.2, {'a': 1.0}, 'hold'], [5.27, {'a': 0.35}, 'hold'], [5.31, {'a': 1.0}, 'hold'], [5.36, {'a': 0.8}, 'hold'], [5.6, {'a': 0}, 'out']]},
         {'id': 'bodenblitz', 'sprite': 'villa_eject_glow.png', 'z': -50, 'sx': 3.6, 'sy': 1.2, 'tint': '#9fc4ff', 'x': 3.0, 'y': -1.5, 'keys': [[0, {'a': 0}, 'hold'], [5.18, {'a': 0}, 'hold'], [5.2, {'a': 0.5}, 'hold'], [5.27, {'a': 0.175}, 'hold'], [5.31, {'a': 0.5}, 'hold'], [5.36, {'a': 0.4}, 'hold'], [5.6, {'a': 0}, 'out']], 's': 1.7969},
     ],
     'player': {'keys': [[0, {'x': 0, 'y': 0, 's': 1}, 'lin']]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -50, 't0': 0, 't1': 6.4, 'rate': 8, 'area': [-4, -1, 4, 2], 'vel': [-0.05, -0.04, 0.05, 0.08], 'life': [3, 5], 'size': [0.03, 0.07], 'tint': '#ffe2b8', 'a': 0.5},
         {'sprite': 'villa_eject_puff.png', 'z': -54, 'burst': 3.75, 'n': 3, 'area': [-2.95, 0.72, -2.25, 0.9], 'vel': [-0.15, 0.3, 0.15, 0.7], 'life': [0.9, 1.5], 'size': [0.2, 0.35], 'grow': 0.8, 'tint': '#9a9aa6', 'a': 0.4},
         {'sprite': 'villa_eject_puff.png', 'z': -54, 'burst': 4.25, 'n': 3, 'area': [2.25, 0.72, 2.95, 0.9], 'vel': [-0.15, 0.3, 0.15, 0.7], 'life': [0.9, 1.5], 'size': [0.2, 0.35], 'grow': 0.8, 'tint': '#9a9aa6', 'a': 0.4},
     ],
     'events': [
         {'t': 0.4, 'sound': 'click', 'vol': 0.12},
         {'t': 1.2, 'sound': 'click', 'vol': 0.12},
         {'t': 2.0, 'sound': 'click', 'vol': 0.12},
         {'t': 2.5, 'sound': 'chime', 'vol': 0.55},
         {'t': 3.0, 'sound': 'chime', 'vol': 0.55},
         {'t': 3.5, 'sound': 'chime', 'vol': 0.55},
         {'t': 4.0, 'sound': 'chime', 'vol': 0.55},
         {'t': 4.5, 'sound': 'chime', 'vol': 0.55},
         {'t': 5.0, 'sound': 'chime', 'vol': 0.55},
         {'t': 2.5, 'shake': [0.15, 0.015]},
         {'t': 3.0, 'shake': [0.15, 0.015]},
         {'t': 3.5, 'shake': [0.15, 0.015]},
         {'t': 4.0, 'shake': [0.15, 0.015]},
         {'t': 4.5, 'shake': [0.15, 0.015]},
         {'t': 5.0, 'shake': [0.15, 0.015]},
         {'t': 3.6, 'sound': 'whoosh', 'vol': 0.15},
         {'t': 4.1, 'sound': 'whoosh', 'vol': 0.15},
         {'t': 5.2, 'flash': ['#cfd8ff', 0.5, 0.4]},
         {'t': 5.25, 'sound': 'rush', 'vol': 0.35},
         {'t': 5.5, 'sound': 'thunder', 'vol': 0.6},
         {'t': 5.6, 'sound': 'clack', 'vol': 0.4},
         {'t': 5.95, 'sound': 'creak', 'vol': 0.45},
     ],
    },
    {
     'id': 'skip_chair',
     'map': 'villa',
     'skip': True,
     'title': 'Leerer Stuhl',
     'length': 6.4,
     'text': [1.0, 2.8],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.04, 'x': 0.3, 'y': -0.3}, 'lin'], [2.0, {'z': 1.1, 'x': 0.4, 'y': -0.3}, 'io'], [3.4, {'z': 1.1, 'x': 0.4, 'y': -0.25}, 'lin'], [3.9, {'z': 1.06, 'x': 0.2, 'y': 0.0}, 'out'], [4.6, {'z': 1.1, 'x': 0.4, 'y': -0.3}, 'io'], [6.4, {'z': 1.12, 'x': 0.4, 'y': -0.3}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'villa_eject_set_bg.jpg', 'z': -100},
         {'id': 'rec', 'sprite': 'villa_eject_glow.png', 'z': -11, 'x': -3.309, 'y': 0.398, 's': 0.7547, 'tint': '#ff4040', 'a': 0.9, 'flicker': {'amp': 1.0, 'f': 2.5, 't0': 5.1, 't1': 6.4}},
         {'id': 'shadow', 'sprite': 'villa_eject_shadow.png', 'z': -30, 'y': 0.45, 's': 2.3, 'keys': [[0, {'x': -6.5, 'a': 0}, 'hold'], [3.35, {'x': -6.5, 'a': 0}, 'hold'], [3.37, {'a': 0.55}, 'hold'], [3.85, {'x': 7}, 'lin'], [3.86, {'a': 0}, 'hold']]},
         {'id': 'dark', 'sprite': 'villa_eject_px.png', 'z': 35, 's': 100, 'tint': '#000000', 'keys': [[0, {'a': 0}, 'hold'], [4.95, {'a': 0}, 'hold'], [5.07, {'a': 0.42}, 'in']]},
         {'id': 'cone', 'sprite': 'villa_eject_cone.png', 'z': -9, 'x': 3.548, 'y': 1.118, 'pivot': [0, 0.5], 'rot': 215.4, 's': 3.0, 'sy': 0.92, 'tint': '#ffe7bb', 'keys': [[0, {'a': 0.46}, 'hold'], [4.85, {'a': 0.46}, 'hold'], [4.9, {'a': 0.85}, 'out'], [5.0, {'a': 0}, 'hold']], 'flicker': {'amp': 0.9, 'f': 9, 't0': 4.55, 't1': 4.9}},
         {'id': 'linse', 'sprite': 'villa_eject_glow.png', 'z': -8, 'sx': 0.62, 'sy': 0.62, 'tint': '#fff2cc', 'x': 3.598, 'y': 1.148, 'keys': [[0, {'a': 1.0}, 'hold'], [4.85, {'a': 1.0}, 'hold'], [4.9, {'a': 1.2}, 'out'], [5.0, {'a': 0}, 'hold']], 'flicker': {'amp': 0.9, 'f': 9, 't0': 4.55, 't1': 4.9}, 's': 1.7969},
         {'id': 'lampGlow', 'sprite': 'villa_eject_glow.png', 'z': -7, 'sx': 1.9, 'sy': 1.9, 'tint': '#ffd890', 'x': 3.598, 'y': 1.148, 'keys': [[0, {'a': 0.55}, 'hold'], [4.85, {'a': 0.55}, 'hold'], [4.9, {'a': 1.1}, 'out'], [5.0, {'a': 0}, 'hold']], 'flicker': {'amp': 0.9, 'f': 9, 't0': 4.55, 't1': 4.9}, 's': 1.7969},
         {'id': 'pool', 'sprite': 'villa_eject_glow.png', 'z': -40, 'sx': 2.7, 'sy': 0.62, 'tint': '#ffe0b0', 'x': 0.5, 'y': -1.24, 'keys': [[0, {'a': 0.26}, 'hold'], [4.85, {'a': 0.26}, 'hold'], [4.9, {'a': 0.5}, 'out'], [5.0, {'a': 0}, 'hold']], 'flicker': {'amp': 0.9, 'f': 9, 't0': 4.55, 't1': 4.9}, 's': 1.7969},
         {'id': 'aus1', 'sprite': 'villa_eject_glow.png', 'z': -41, 'sx': 7.0, 'sy': 3.6, 'tint': '#0a0614', 'x': 0.5, 'y': -1.1, 'keys': [[0, {'a': 0}, 'hold'], [4.92, {'a': 0}, 'hold'], [5.02, {'a': 0.62}, 'out']], 's': 1.7969},
         {'id': 'aus2', 'sprite': 'villa_eject_glow.png', 'z': -41, 'sx': 3.4, 'sy': 3.4, 'tint': '#0a0614', 'x': 3.398, 'y': 0.948, 'keys': [[0, {'a': 0}, 'hold'], [4.92, {'a': 0}, 'hold'], [5.02, {'a': 0.42}, 'out']], 's': 1.7969},
         {'id': 'crewA0', 'z': 2, 'sprite': 'villa_eject_crew_a.png', 'pivot': [0.49467, 0.50323], 's': 1.05, 'keys': [[0, {'x': -6.5, 'sx': 1, 'rot': 0}, 'lin'], [1.4, {'x': -1.3}, 'out'], [3.5, {'sx': 1}, 'hold'], [3.55, {'sx': -1}, 'hold'], [4.2, {'sx': -1}, 'hold'], [4.25, {'sx': 1}, 'hold'], [5.9, {'y': -0.77}, 'hold'], [6.0, {'y': -0.4}, 'out'], [6.12, {'y': -0.77}, 'in'], [3.46, {'y': -0.77}, 'hold'], [3.54, {'y': -0.57}, 'out'], [3.66, {'y': -0.77}, 'in'], [0, {'a': 1}, 'hold'], [0.13, {'a': 0}, 'hold'], [0.26, {'a': 1}, 'hold'], [0.39, {'a': 0}, 'hold'], [0.52, {'a': 1}, 'hold'], [0.65, {'a': 0}, 'hold'], [0.78, {'a': 1}, 'hold'], [0.91, {'a': 0}, 'hold'], [1.04, {'a': 1}, 'hold'], [1.17, {'a': 0}, 'hold'], [1.43, {'a': 1}, 'hold']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.4, 't0': 0, 't1': 1.4}, {'p': 'y', 'amp': 0.06, 'f': 3, 't0': 2.0, 't1': 2.5}, {'p': 'rot', 'amp': 5, 'f': 3, 't0': 2.0, 't1': 2.5}]},
         {'id': 'crewA1', 'z': 2, 'sprite': 'villa_eject_crew_a_walk.png', 'pivot': [0.49467, 0.50054], 's': 1.05, 'keys': [[0, {'x': -6.5, 'sx': 1, 'rot': 0}, 'lin'], [1.4, {'x': -1.3}, 'out'], [3.5, {'sx': 1}, 'hold'], [3.55, {'sx': -1}, 'hold'], [4.2, {'sx': -1}, 'hold'], [4.25, {'sx': 1}, 'hold'], [5.9, {'y': -0.77}, 'hold'], [6.0, {'y': -0.4}, 'out'], [6.12, {'y': -0.77}, 'in'], [3.46, {'y': -0.77}, 'hold'], [3.54, {'y': -0.57}, 'out'], [3.66, {'y': -0.77}, 'in'], [0, {'a': 0}, 'hold'], [0.13, {'a': 1}, 'hold'], [0.26, {'a': 0}, 'hold'], [0.39, {'a': 1}, 'hold'], [0.52, {'a': 0}, 'hold'], [0.65, {'a': 1}, 'hold'], [0.78, {'a': 0}, 'hold'], [0.91, {'a': 1}, 'hold'], [1.04, {'a': 0}, 'hold'], [1.17, {'a': 1}, 'hold'], [1.3, {'a': 0}, 'hold']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.4, 't0': 0, 't1': 1.4}, {'p': 'y', 'amp': 0.06, 'f': 3, 't0': 2.0, 't1': 2.5}, {'p': 'rot', 'amp': 5, 'f': 3, 't0': 2.0, 't1': 2.5}]},
         {'id': 'crewB0', 'z': 3, 'sprite': 'villa_eject_crew_b.png', 'pivot': [0.40583, 0.46567], 's': 1.05, 'keys': [[0, {'y': -0.77}, 'hold'], [0, {'x': 7, 'sx': -1, 'rot': 0}, 'lin'], [1.4, {'x': 2.5}, 'out'], [2.6, {'rot': 0}, 'hold'], [2.9, {'rot': 9}, 'io'], [3.3, {'rot': 0}, 'io'], [3.55, {'sx': -1}, 'hold'], [3.6, {'sx': 1}, 'hold'], [4.25, {'sx': 1}, 'hold'], [4.3, {'sx': -1}, 'hold'], [3.4, {'y': -0.77}, 'hold'], [3.48, {'y': -0.61}, 'out'], [3.6, {'y': -0.77}, 'in'], [5.94, {'y': -0.77}, 'hold'], [6.02, {'y': -0.55}, 'out'], [6.14, {'y': -0.77}, 'in'], [0, {'a': 1}, 'hold'], [0.13, {'a': 0}, 'hold'], [0.26, {'a': 1}, 'hold'], [0.39, {'a': 0}, 'hold'], [0.52, {'a': 1}, 'hold'], [0.65, {'a': 0}, 'hold'], [0.78, {'a': 1}, 'hold'], [0.91, {'a': 0}, 'hold'], [1.04, {'a': 1}, 'hold'], [1.17, {'a': 0}, 'hold'], [1.43, {'a': 1}, 'hold']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.4, 't0': 0, 't1': 1.4, 'ph': 1.2}]},
         {'id': 'crewB1', 'z': 3, 'sprite': 'villa_eject_crew_b_walk.png', 'pivot': [0.40583, 0.463], 's': 1.05, 'keys': [[0, {'y': -0.77}, 'hold'], [0, {'x': 7, 'sx': -1, 'rot': 0}, 'lin'], [1.4, {'x': 2.5}, 'out'], [2.6, {'rot': 0}, 'hold'], [2.9, {'rot': 9}, 'io'], [3.3, {'rot': 0}, 'io'], [3.55, {'sx': -1}, 'hold'], [3.6, {'sx': 1}, 'hold'], [4.25, {'sx': 1}, 'hold'], [4.3, {'sx': -1}, 'hold'], [3.4, {'y': -0.77}, 'hold'], [3.48, {'y': -0.61}, 'out'], [3.6, {'y': -0.77}, 'in'], [5.94, {'y': -0.77}, 'hold'], [6.02, {'y': -0.55}, 'out'], [6.14, {'y': -0.77}, 'in'], [0, {'a': 0}, 'hold'], [0.13, {'a': 1}, 'hold'], [0.26, {'a': 0}, 'hold'], [0.39, {'a': 1}, 'hold'], [0.52, {'a': 0}, 'hold'], [0.65, {'a': 1}, 'hold'], [0.78, {'a': 0}, 'hold'], [0.91, {'a': 1}, 'hold'], [1.04, {'a': 0}, 'hold'], [1.17, {'a': 1}, 'hold'], [1.3, {'a': 0}, 'hold']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.4, 't0': 0, 't1': 1.4, 'ph': 1.2}]},
         {'id': 'chairshadow', 'sprite': 'villa_eject_glow.png', 'z': -6, 'sx': 1.5, 'sy': 0.26, 'tint': '#000000', 'x': 0.5, 'y': -1.4, 'a': 0.55, 's': 1.7969},
         {'id': 'chair', 'z': -5, 'sprite': 'villa_eject_chair.png', 'pivot': [0.52804, 0.02957], 's': 0.9979, 'x': 0.5, 'y': -1.42, 'keys': [[0, {'rot': 0, 'sy': 1}, 'hold'], [3.42, {'rot': 0}, 'hold'], [3.54, {'rot': -7}, 'out'], [3.7, {'rot': 2}, 'in'], [3.8, {'rot': -1.5}, 'out'], [3.9, {'rot': 0}, 'io'], [5.22, {'sy': 1}, 'hold'], [5.34, {'sy': 0.945}, 'out'], [5.48, {'sy': 0.985}, 'io'], [5.6, {'sy': 0.965}, 'io'], [6.4, {'sy': 0.965}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 0.7, 'f': 2.6, 't0': 5.3, 't1': 5.7}]},
         {'id': 'augen', 'sprite': 'villa_eject_eyes.png', 'z': 37, 'x': 0.5, 'y': -0.33, 's': 0.5, 'tint': '#ffd98a', 'keys': [[0, {'a': 0}, 'hold'], [5.62, {'a': 0}, 'hold'], [5.78, {'a': 1}, 'out'], [6.1, {'a': 1, 'sy': 1}, 'hold'], [6.14, {'sy': 0.1}, 'in'], [6.2, {'sy': 1}, 'out']]},
         {'id': 'augenschein', 'sprite': 'villa_eject_glow.png', 'z': 36, 'sx': 0.9, 'sy': 0.5, 'tint': '#ffb860', 'x': 0.5, 'y': -0.33, 'keys': [[0, {'a': 0}, 'hold'], [5.62, {'a': 0}, 'hold'], [5.85, {'a': 0.35}, 'out']], 's': 1.7969},
         {'id': 'reel0', 'z': -11, 'sprite': 'villa_eject_reel.png', 'pivot': [0.50562, 0.5], 's': 0.855, 'x': -3.113, 'y': 0.728, 'keys': [[0, {'rot': 0}, 'hold'], [5.5, {'rot': 0}, 'in'], [5.8, {'rot': -60}, 'lin'], [6.4, {'rot': -330}, 'lin']]},
         {'id': 'reel1', 'z': -11, 'sprite': 'villa_eject_reel.png', 'pivot': [0.50562, 0.5], 's': 0.855, 'x': -2.708, 'y': 0.667, 'keys': [[0, {'rot': 40}, 'hold'], [5.5, {'rot': 40}, 'in'], [5.8, {'rot': -20}, 'lin'], [6.4, {'rot': -290}, 'lin']]},
     ],
     'player': {'keys': [[0, {'x': 0, 'y': 0, 's': 1}, 'lin']]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -9, 't0': 0, 't1': 4.9, 'rate': 9, 'area': [0.2, -1.0, 3.198, 1.048], 'vel': [-0.05, -0.05, 0.05, 0.08], 'life': [2.5, 4], 'size': [0.04, 0.09], 'tint': '#ffe7bb', 'a': 0.6},
         {'sprite': 'villa_eject_mote.png', 'z': -6, 'burst': 4.9, 'n': 24, 'area': [3.498, 1.028, 3.698, 1.268], 'vel': [-2, -2, 2, 1.5], 'acc': [0, -7], 'drag': 0.5, 'life': [0.5, 1.0], 'size': [0.06, 0.13], 'tint': '#ffe7bb', 'a': 0.9},
         {'sprite': 'villa_eject_puff.png', 'z': -6, 'burst': 4.95, 'n': 5, 'area': [3.498, 1.148, 3.698, 1.248], 'vel': [-0.2, 0.4, 0.2, 0.9], 'drag': 0.8, 'life': [1.0, 1.6], 'size': [0.22, 0.4], 'grow': 0.9, 'tint': '#c8c0cc', 'a': 0.45},
     ],
     'events': [
         {'t': 0.2, 'sound': 'step', 'vol': 0.16},
         {'t': 0.57, 'sound': 'step', 'vol': 0.16},
         {'t': 0.93, 'sound': 'step', 'vol': 0.16},
         {'t': 1.3, 'sound': 'step', 'vol': 0.16},
         {'t': 0.3, 'sound': 'step', 'vol': 0.14},
         {'t': 0.67, 'sound': 'step', 'vol': 0.14},
         {'t': 1.03, 'sound': 'step', 'vol': 0.14},
         {'t': 1.4, 'sound': 'step', 'vol': 0.14},
         {'t': 2.1, 'sound': 'click', 'vol': 0.2},
         {'t': 2.8, 'sound': 'creak', 'vol': 0.2},
         {'t': 3.3, 'sound': 'rush', 'vol': 0.4},
         {'t': 3.55, 'sound': 'twig', 'vol': 0.4},
         {'t': 3.6, 'sound': 'step', 'vol': 0.2},
         {'t': 4.25, 'sound': 'step', 'vol': 0.2},
         {'t': 4.9, 'sound': 'pop', 'vol': 0.9},
         {'t': 4.9, 'flash': ['#fff2d6', 0.6, 0.2]},
         {'t': 4.95, 'sound': 'sizzle', 'vol': 0.3},
         {'t': 5.5, 'sound': 'click', 'vol': 0.35},
         {'t': 5.95, 'sound': 'step', 'vol': 0.4},
         {'t': 6.1, 'sound': 'thud', 'vol': 0.3},
     ],
    },
]


# ============================================================================ Pruefung und Ausgabe

def lint():
    """Prueft Schluessel, Klangnamen, Easings, Eigenschaften, Zeitfenster und Verweise; meldet ausserdem
    Eigenschaften, die ueber mehrere Keys hinweg gleiten (wie eject_scenes.lint). Rueckgabe: Zahl der Fehler."""
    errors = 0

    def err(msg):
        nonlocal errors
        errors += 1
        print("  FEHLER:", msg)

    ids = set()
    for sc in SCENES:
        for k in ("id", "map", "title", "length", "text", "bounds", "camera", "objects", "player", "emitters", "events"):
            if k not in sc:
                err(f"{sc.get('id')}: Schluessel {k} fehlt")
        if sc["id"] in ids:
            err(f"{sc['id']}: doppelte Szenen-Id")
        ids.add(sc["id"])
        if sc["map"] != "villa":
            err(f"{sc['id']}: map muss villa sein")
        if not 5.0 <= sc["length"] <= 7.0:
            err(f"{sc['id']}: Laenge {sc['length']} nicht in 5..7 s")
        at, dur = sc["text"]
        if at + dur > sc["length"] - 1.0:
            err(f"{sc['id']}: Textfenster {at}+{dur} endet zu spaet")
        obj_ids = {o["id"] for o in sc["objects"]}
        if len(obj_ids) != len(sc["objects"]):
            err(f"{sc['id']}: doppelte Objekt-Ids")
        for o in sc["objects"]:
            p = o.get("parent")
            if p and p != "player" and p not in obj_ids:
                err(f"{sc['id']}/{o['id']}: parent {p} unbekannt")
            for w in o.get("wobble", []):
                if w["p"] not in PROPS or "amp" not in w or "f" not in w:
                    err(f"{sc['id']}/{o['id']}: wobble {w}")
            if "flicker" in o and not {"amp", "f"} <= set(o["flicker"]):
                err(f"{sc['id']}/{o['id']}: flicker {o['flicker']}")
        pl = sc["player"]
        if pl.get("parent") and pl["parent"] not in obj_ids:
            err(f"{sc['id']}/player: parent {pl['parent']} unbekannt")
        if sc.get("skip") and "hide" in pl:
            err(f"{sc['id']}: Skip-Szene mit hide")
        if not sc.get("skip") and "hide" not in pl:
            err(f"{sc['id']}: Spieler-Szene ohne hide")
        if "hide" in pl and pl["hide"] > sc["length"] - 1.0:
            err(f"{sc['id']}: hide {pl['hide']} zu spaet")
        for o in sc["objects"] + [dict(pl, id="player")] + [{"id": "camera", "keys": sc["camera"]}]:
            ks = sorted(o.get("keys", []), key=lambda k: k[0])
            last = {}
            for i, (t, props, ease) in enumerate(ks):
                if ease not in EASES:
                    err(f"{sc['id']}/{o['id']}: ease {ease}")
                if t < 0 or t > sc["length"] + 0.01:
                    err(f"{sc['id']}/{o['id']}: Key bei {t}s ausserhalb der Szene")
                for pr, v in props.items():
                    if pr not in PROPS and not (o["id"] == "camera" and pr == "z"):
                        err(f"{sc['id']}/{o['id']}: Eigenschaft {pr}")
                    if pr in ("arc", "flip"):
                        continue
                    if pr in last:
                        j, t0, v0 = last[pr]
                        if i - j > 2 and v != v0 and ease != "hold":
                            print(f"  pruefen: {sc['id']}/{o['id']}.{pr} gleitet {t0}s -> {t}s ({v0} -> {v})")
                    last[pr] = (i, t, v)
        for e in sc["emitters"]:
            if "burst" in e:
                if "n" not in e:
                    err(f"{sc['id']}: burst ohne n ({e['sprite']})")
            elif not {"t0", "t1", "rate"} <= set(e):
                err(f"{sc['id']}: Emitter ohne t0/t1/rate ({e['sprite']})")
            if not e["sprite"].startswith("villa_eject_"):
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
    for sc in SCENES:
        for o in sc["objects"]:
            sp = o.get("sprite")
            if sp and not sp.startswith("villa_eject_"):
                err(f"{sc['id']}/{o['id']}: Sprite {sp} liegt nicht unter villa_eject_*")
    return errors


def sprites():
    """Alle Sprite-Dateinamen, die die Szenen brauchen (fuer gen_villa_eject.py und das Kino)."""
    names = set()
    for sc in SCENES:
        for o in sc["objects"]:
            if o.get("sprite"):
                names.add(o["sprite"])
        for e in sc["emitters"]:
            names.add(e["sprite"])
    return sorted(names)


# Daempfung aller Effekte: hier nachregeln statt in den Szenen (wie bei Atlas).
FX = {"shake": 0.55, "flash": 0.55, "flicker": 0.65, "glow": 0.9, "rate": 0.75, "burst": 0.8, "palpha": 0.85,
      "vignette": 0.6, "volume": 0.55}
GLOWS = (GLOW, CONE)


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
        if o.get("sprite") in GLOWS:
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
        print(f"  {sc['id']:14s} {sc['length']:.1f} s  {'skip' if sc.get('skip') else 'player'}  {sc['title']}")
    print("  sprites:", ", ".join(sprites()))


if __name__ == "__main__":
    main()
