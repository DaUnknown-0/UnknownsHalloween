# Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
# Licensed under GPL-3.0-or-later. See LICENSE for details.
#
# graveyard_eject.py - Regie der Rauswurf-Szenen auf Ravenhollow Cemetery -> Resources/graveyard_eject/graveyard_eject.json.
#
# Gleiches Format wie villa_eject.py (Objekte mit Keyframes je Eigenschaft, Partikel-Emitter, Kamera, Ereignisse),
# abgespielt von Villa/EjectEngine.cs. Einheiten: 1 = 180 px der Grafik, Ursprung Bildmitte, y nach oben,
# sichtbar 11 x 6,2 bei Zoom 1. Die Grafik erzeugt gen_graveyard_eject.py; die allgemeinen Partikel
# (Glimmen, Staub, Tropfen ...) kommen aus der Villa.
#
# Vier Szenen mit Spieler, eine Skip-Szene (Rabenrat) und eine Sonderszene "special_sadako", die nur
# spielt, wenn der Ausgeworfene das Sadako-Kostuem traegt (GraveyardEject.cs waehlt sie gezielt aus;
# Szenen mit "special_" am Anfang fallen aus der Zufallsauswahl).
#
#     python tools/graveyard_eject.py

import json
import math
from pathlib import Path

from gen_graveyard_eject import PERCH

OUT = Path(__file__).resolve().parent.parent / "Resources" / "graveyard_eject" / "graveyard_eject.json"
SOUNDS = {"boom", "chime", "clack", "click", "creak", "fire", "grind", "growl", "organ", "owl", "pop", "rush",
          "sizzle", "slam", "splash", "step", "thud", "thunder", "twig", "whoosh", "zap"}
EASES = {"lin", "in", "out", "io", "back", "inback", "hold"}
PROPS = {"x", "y", "rot", "sx", "sy", "s", "a", "b", "flip", "arc"}
SPRITE_PREFIX = ("gy_eject_", "villa_eject_", "task_eject_")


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


def steps(t0, t1, n, vol=0.2):
    """Schritte in gleichmaessigem Abstand."""
    return [ev(round(t0 + (t1 - t0) * k / max(1, n - 1), 2), sound="step", vol=vol) for k in range(n)]


def jerk(t0, poses, move=0.07, pause=0.16):
    """Ruckartige Bewegung: je Pose ein schneller Satz, dann Stillstand (Stop-Motion)."""
    ks, t = [], t0
    for i, p in enumerate(poses):
        if i:
            ks.append(key(t, "lin", **poses[i - 1]))
            t += move
            ks.append(key(t, "out", **p))
        else:
            ks.append(key(t, "hold", **p))
        t += pause
    return ks


GLOW, MOTE, PUFF, STREAK, DROP, RIPPLE, LEAF, FLAME, MIST, PX, EYES, CLOUD = (
    "villa_eject_glow.png", "villa_eject_mote.png", "villa_eject_puff.png", "villa_eject_streak.png",
    "villa_eject_droplet.png", "villa_eject_ripple.png", "villa_eject_leaf.png", "villa_eject_flame.png",
    "villa_eject_mist.png", "villa_eject_px.png", "villa_eject_eyes.png", "villa_eject_cloud.png")

FLOOR_Y = -0.75          # Mitte der Spielerfigur, wenn sie auf dem Boden steht (Boden bei -1,25)
# 23.12.2026: alle Szenen neu gezeichnet (Bilder aus Blender).
# Die Szenen stehen hier als fertige Daten, ungedaempft; Zeiten in Sekunden, Orte in Szeneneinheiten (1 = 180 Bildpunkte).
SCENES = [
    {
     'id': 'grave',
     'map': 'graveyard',
     'title': 'Das offene Grab',
     'length': 7.4,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.06, 'x': -0.8, 'y': -0.2}, 'lin'], [2.1, {'z': 1.12, 'x': 0.2, 'y': -0.45}, 'io'], [2.9, {'z': 1.18, 'x': 0.5, 'y': -0.6}, 'out'], [4.6, {'z': 1.12, 'x': 1.1, 'y': -0.45}, 'io'], [6.0, {'z': 1.16, 'x': 0.8, 'y': -0.5}, 'io'], [7.4, {'z': 1.14, 'x': 0.7, 'y': -0.45}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'gy_eject_grave_bg.jpg', 'z': -100},
         {'id': 'mist1', 'sprite': 'villa_eject_mist.png', 'z': 20, 'x': -2.6, 'y': -2.3, 's': 2.8, 'a': 0.38, 'tint': '#aab4c8', 'wobble': [{'p': 'x', 'amp': 0.3, 'f': 0.12}]},
         {'id': 'mist2', 'sprite': 'villa_eject_mist.png', 'z': 20, 'x': 3.4, 'y': -2.6, 's': 3.2, 'a': 0.32, 'tint': '#aab4c8', 'wobble': [{'p': 'x', 'amp': 0.35, 'f': 0.1, 'ph': 2}]},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.5, 'sx': 1.1, 'sy': 0.22, 'tint': '#000000', 'a': 0.45, 's': 1.7969},
         {'id': 'moonglow', 'sprite': 'villa_eject_glow.png', 'z': -96, 'sx': 2.0, 'sy': 2.0, 'tint': '#c8dcf4', 'x': -1.75, 'y': 0.93, 'a': 0.26, 'flicker': {'amp': 0.2, 'f': 0.3}, 's': 1.7969},
         {'id': 'poleGlow', 'sprite': 'villa_eject_glow.png', 'z': -90, 'sx': 1.5, 'sy': 1.5, 'tint': '#ffc070', 'x': -2.43, 'y': 0.32, 'a': 0.34, 'flicker': {'amp': 0.3, 'f': 4.6}, 's': 1.7969},
         {'id': 'groundGlow', 'sprite': 'villa_eject_glow.png', 'z': -89, 'sx': 1.5, 'sy': 1.1, 'tint': '#ffb050', 'x': 2.02, 'y': -1.02, 'a': 0.42, 'flicker': {'amp': 0.34, 'f': 5.3}, 's': 1.7969},
         {'id': 'pumpGlow', 'sprite': 'villa_eject_glow.png', 'z': -88, 'sx': 1.7, 'sy': 0.9, 'tint': '#ff9a3a', 'x': 4.05, 'y': -1.15, 'a': 0.34, 'flicker': {'amp': 0.4, 'f': 3.7}, 's': 1.7969},
         {'id': 'chapelGlow', 'sprite': 'villa_eject_glow.png', 'z': -92, 'sx': 2.2, 'sy': 1.3, 'tint': '#ffb060', 'x': 3.52, 'y': 0.95, 'a': 0.18, 'flicker': {'amp': 0.2, 'f': 0.8}, 's': 1.7969},
         {'id': 'headstone', 'z': -18, 'sprite': 'gy_eject_headstone.png', 'pivot': [0.5, 0.08074], 's': 1.0, 'x': 0.6, 'keys': [[0, {'y': 4.8, 'sx': 1, 'sy': 1, 'rot': 0}, 'hold'], [5.25, {'y': 4.8, 'rot': 0}, 'hold'], [5.6, {'y': -1.04, 'rot': -3}, 'in'], [5.66, {'sx': 1.09, 'sy': 0.88}, 'out'], [5.8, {'sx': 0.98, 'sy': 1.04, 'rot': 2}, 'io'], [5.95, {'sx': 1, 'sy': 1, 'rot': 0}, 'io']]},
         {'id': 'mound', 'z': -15, 'sprite': 'gy_eject_mound.png', 'pivot': [0.49857, 0.14742], 's': 1.0, 'x': 2.8, 'y': -1.38, 'keys': [[0, {'sx': 1, 'sy': 1}, 'hold'], [3.27, {'sx': 1.0, 'sy': 1.0}, 'hold'], [3.35, {'sx': 1.03, 'sy': 0.92}, 'out'], [3.51, {'sx': 0.92, 'sy': 0.83}, 'out'], [3.87, {'sx': 0.92, 'sy': 0.83}, 'hold'], [3.95, {'sx': 0.95, 'sy': 0.75}, 'out'], [4.11, {'sx': 0.84, 'sy': 0.66}, 'out'], [4.47, {'sx': 0.84, 'sy': 0.66}, 'hold'], [4.55, {'sx': 0.87, 'sy': 0.58}, 'out'], [4.71, {'sx': 0.76, 'sy': 0.49}, 'out']]},
         {'id': 'shovel', 'z': -16, 'sprite': 'gy_eject_shovel.png', 'pivot': [0.49412, 0.01137], 's': 1.0, 'keys': [[0, {'x': 2.9, 'y': -0.98, 'rot': -14}, 'hold'], [2.95, {'x': 2.9, 'y': -0.98, 'rot': -14}, 'hold'], [3.15, {'x': 2.85, 'y': -0.45, 'rot': 4}, 'out'], [3.25, {'x': 2.75, 'y': -0.95, 'rot': 26}, 'in'], [3.43, {'x': 2.6, 'y': -0.5, 'rot': -6}, 'out'], [3.61, {'x': 1.75, 'y': -0.35, 'rot': 58}, 'io'], [3.77, {'x': 2.85, 'y': -0.45, 'rot': 10}, 'io'], [3.85, {'x': 2.75, 'y': -0.95, 'rot': 26}, 'in'], [4.03, {'x': 2.6, 'y': -0.5, 'rot': -6}, 'out'], [4.21, {'x': 1.75, 'y': -0.35, 'rot': 58}, 'io'], [4.37, {'x': 2.85, 'y': -0.45, 'rot': 10}, 'io'], [4.45, {'x': 2.75, 'y': -0.95, 'rot': 26}, 'in'], [4.63, {'x': 2.6, 'y': -0.5, 'rot': -6}, 'out'], [4.81, {'x': 1.75, 'y': -0.35, 'rot': 58}, 'io'], [4.97, {'x': 2.85, 'y': -0.45, 'rot': 10}, 'io'], [5.05, {'x': 0.75, 'y': -0.9, 'rot': 84}, 'io'], [5.15, {'y': -1.08}, 'in'], [5.25, {'y': -0.88}, 'out'], [5.35, {'y': -1.08}, 'in'], [5.5, {'x': 2.1, 'y': -0.7, 'rot': -10}, 'out'], [5.75, {'x': 2.15, 'y': -1.25, 'rot': -12}, 'in']], 'wobble': [{'p': 'rot', 'amp': 3, 'f': 1.3, 't0': 3.1, 't1': 5.0}]},
         {'id': 'shovelGlow', 'sprite': 'villa_eject_glow.png', 'z': -17, 'parent': 'shovel', 'y': 0.9, 'sx': 0.9, 'sy': 1.4, 'tint': '#9fe8c8', 'keys': [[0, {'a': 0}, 'hold'], [2.95, {'a': 0}, 'hold'], [3.2, {'a': 0.3}, 'out'], [5.6, {'a': 0.3}, 'hold'], [6.0, {'a': 0}, 'io']], 's': 1.7969},
         {'id': 'grabHand', 'z': 0, 'sprite': 'gy_eject_hand.png', 'pivot': [0.58294, 0.18373], 's': 0.98, 'x': 0.48, 'keys': [[0, {'y': -2.6, 'rot': 0}, 'hold'], [2.2, {'y': -2.6}, 'hold'], [2.38, {'y': -1.8, 'rot': -8}, 'back'], [2.5, {'y': -1.8, 'rot': -8}, 'hold'], [2.62, {'y': -1.76, 'rot': -12}, 'out'], [2.85, {'y': -2.6, 'rot': 4}, 'in'], [0, {'a': 0}, 'hold'], [2.21, {'a': 1}, 'hold'], [2.4, {'a': 0}, 'hold']]},
         {'id': 'gripHand', 'z': 0, 'sprite': 'gy_eject_hand_grip.png', 'pivot': [0.56667, 0.21159], 's': 0.98, 'x': 0.48, 'keys': [[0, {'y': -2.6, 'rot': 0}, 'hold'], [2.2, {'y': -2.6}, 'hold'], [2.38, {'y': -1.8, 'rot': -8}, 'back'], [2.5, {'y': -1.8, 'rot': -8}, 'hold'], [2.62, {'y': -1.76, 'rot': -12}, 'out'], [2.85, {'y': -2.6, 'rot': 4}, 'in'], [0, {'a': 0}, 'hold'], [2.4, {'a': 1}, 'hold'], [2.88, {'a': 0}, 'hold']]},
         {'id': 'waveHand', 'z': 1, 'sprite': 'gy_eject_hand.png', 'pivot': [0.58294, 0.18373], 's': 0.8, 'x': 1.1, 'keys': [[0, {'y': -2.35, 'a': 0, 'rot': 0}, 'hold'], [6.12, {'a': 1, 'y': -2.35}, 'hold'], [6.45, {'y': -1.72}, 'back'], [7.0, {'y': -1.72}, 'hold'], [7.35, {'y': -2.35}, 'in']], 'wobble': [{'p': 'rot', 'amp': 16, 'f': 2.6, 't0': 6.45, 't1': 7.0}]},
         {'id': 'fill', 'z': 2, 'sprite': 'gy_eject_fill.png', 'pivot': [0.49905, 0.25556], 's': 1.0, 'x': 0.6, 'keys': [[0, {'a': 0, 'y': -2.24, 'sx': 1, 'sy': 1}, 'hold'], [3.67, {'a': 1}, 'hold'], [3.67, {'y': -2.24}, 'hold'], [3.77, {'y': -1.98}, 'back'], [4.27, {'y': -1.98}, 'hold'], [4.37, {'y': -1.78}, 'back'], [4.87, {'y': -1.78}, 'hold'], [4.97, {'y': -1.59}, 'back'], [5.15, {'sy': 1, 'sx': 1}, 'hold'], [5.2, {'sy': 0.9, 'sx': 1.015}, 'out'], [5.35, {'sy': 0.9}, 'hold'], [5.4, {'sy': 0.8, 'sx': 1.02}, 'out']]},
         {'id': 'lip', 'z': 5, 'sprite': 'gy_eject_pit_lip.png', 'pivot': [0.5, 1], 's': 1.0, 'x': 0.6444, 'y': -1.5},
     ],
     'player': {'hide': 2.92, 'keys': [[0, {'x': -6.6, 'y': -0.62, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'a': 1, 'flip': 1}, 'lin'], [2.0, {'x': 0.4}, 'out'], [2.2, {'rot': -9}, 'io'], [2.26, {'sx': 1, 'sy': 1, 'y': -0.62}, 'hold'], [2.33, {'sx': 0.88, 'sy': 1.16, 'y': -0.5, 'rot': 4}, 'out'], [2.48, {'sx': 1, 'sy': 1, 'y': -0.62, 'rot': 6}, 'in'], [2.55, {'y': -0.62}, 'hold'], [2.86, {'y': -1.6, 'rot': -14}, 'in'], [2.72, {'a': 1}, 'hold'], [2.88, {'a': 0}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 2.0}, {'p': 'x', 'amp': 0.04, 'f': 14, 't0': 2.45, 't1': 2.85}]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -50, 't0': 0, 't1': 7.4, 'rate': 4, 'area': [-5, -1.2, 5, 1.6], 'vel': [-0.08, -0.04, 0.08, 0.08], 'life': [3, 5], 'size': [0.03, 0.06], 'tint': '#c8d4ea', 'a': 0.45},
         {'sprite': 'gy_eject_clod.png', 'z': 6, 'burst': 2.22, 'n': 12, 'area': [0.2, -1.6, 0.9, -1.5], 'vel': [-1.2, 1.2, 1.2, 3.0], 'acc': [0, -9], 'life': [0.4, 0.7], 'size': [0.072, 0.16], 'spin': [-400, 400], 'tint': '#7a5638', 'a': 0.95},
         {'sprite': 'villa_eject_puff.png', 'z': 6, 'burst': 2.88, 'n': 4, 'area': [0.0, -1.5, 1.2, -1.4], 'vel': [-0.4, 0.3, 0.4, 0.8], 'drag': 1.5, 'life': [0.7, 1.1], 'size': [0.35, 0.55], 'grow': 0.7, 'tint': '#8a7460', 'a': 0.35},
         {'sprite': 'gy_eject_clod.png', 'z': 4, 'burst': 3.61, 'n': 16, 'area': [1.3, -0.3, 1.6, -0.15], 'vel': [-2.6, 0.2, -1.0, 1.6], 'acc': [0, -9], 'life': [0.35, 0.55], 'size': [0.072, 0.189], 'spin': [-500, 500], 'tint': '#7a5638', 'a': 0.95},
         {'sprite': 'villa_eject_puff.png', 'z': 4, 'burst': 3.8, 'n': 3, 'area': [0.0, -1.5, 1.2, -1.3], 'vel': [-0.3, 0.2, 0.3, 0.6], 'drag': 1.5, 'life': [0.6, 1.0], 'size': [0.3, 0.5], 'grow': 0.6, 'tint': '#8a7460', 'a': 0.3},
         {'sprite': 'gy_eject_clod.png', 'z': -14, 'burst': 3.3, 'n': 6, 'area': [2.5, -0.75, 3.0, -0.6], 'vel': [-0.8, 0.6, 0.8, 1.6], 'acc': [0, -8], 'life': [0.3, 0.5], 'size': [0.058, 0.131], 'tint': '#6a4a32', 'a': 0.9},
         {'sprite': 'gy_eject_clod.png', 'z': 4, 'burst': 4.21, 'n': 16, 'area': [1.3, -0.3, 1.6, -0.15], 'vel': [-2.6, 0.2, -1.0, 1.6], 'acc': [0, -9], 'life': [0.35, 0.55], 'size': [0.072, 0.189], 'spin': [-500, 500], 'tint': '#7a5638', 'a': 0.95},
         {'sprite': 'villa_eject_puff.png', 'z': 4, 'burst': 4.4, 'n': 3, 'area': [0.0, -1.5, 1.2, -1.3], 'vel': [-0.3, 0.2, 0.3, 0.6], 'drag': 1.5, 'life': [0.6, 1.0], 'size': [0.3, 0.5], 'grow': 0.6, 'tint': '#8a7460', 'a': 0.3},
         {'sprite': 'gy_eject_clod.png', 'z': -14, 'burst': 3.9, 'n': 6, 'area': [2.5, -0.75, 3.0, -0.6], 'vel': [-0.8, 0.6, 0.8, 1.6], 'acc': [0, -8], 'life': [0.3, 0.5], 'size': [0.058, 0.131], 'tint': '#6a4a32', 'a': 0.9},
         {'sprite': 'gy_eject_clod.png', 'z': 4, 'burst': 4.81, 'n': 16, 'area': [1.3, -0.3, 1.6, -0.15], 'vel': [-2.6, 0.2, -1.0, 1.6], 'acc': [0, -9], 'life': [0.35, 0.55], 'size': [0.072, 0.189], 'spin': [-500, 500], 'tint': '#7a5638', 'a': 0.95},
         {'sprite': 'villa_eject_puff.png', 'z': 4, 'burst': 5.0, 'n': 3, 'area': [0.0, -1.5, 1.2, -1.3], 'vel': [-0.3, 0.2, 0.3, 0.6], 'drag': 1.5, 'life': [0.6, 1.0], 'size': [0.3, 0.5], 'grow': 0.6, 'tint': '#8a7460', 'a': 0.3},
         {'sprite': 'gy_eject_clod.png', 'z': -14, 'burst': 4.5, 'n': 6, 'area': [2.5, -0.75, 3.0, -0.6], 'vel': [-0.8, 0.6, 0.8, 1.6], 'acc': [0, -8], 'life': [0.3, 0.5], 'size': [0.058, 0.131], 'tint': '#6a4a32', 'a': 0.9},
         {'sprite': 'villa_eject_puff.png', 'z': -17, 'burst': 5.6, 'n': 6, 'area': [0.0, -1.1, 1.2, -0.95], 'vel': [-0.8, 0.1, 0.8, 0.5], 'drag': 1.6, 'life': [0.7, 1.2], 'size': [0.3, 0.5], 'grow': 0.7, 'tint': '#9a90a4', 'a': 0.35},
         {'sprite': 'gy_eject_clod.png', 'z': 3, 'burst': 6.12, 'n': 7, 'area': [0.95, -1.35, 1.25, -1.25], 'vel': [-0.7, 0.8, 0.7, 1.8], 'acc': [0, -8], 'life': [0.3, 0.5], 'size': [0.058, 0.131], 'tint': '#7a5638', 'a': 0.9},
         {'sprite': 'villa_eject_leaf.png', 'z': -14, 'burst': 5.6, 'n': 7, 'area': [-0.1, -1.0, 1.3, -0.8], 'vel': [-1.0, 0.5, 1.0, 1.4], 'acc': [0, -2.4], 'drag': 0.8, 'life': [0.9, 1.4], 'size': [0.09, 0.14], 'spin': [-300, 300], 'rot': [0, 360], 'tint': '#c07a40', 'a': 1},
     ],
     'events': [
         {'t': 0.3, 'sound': 'step', 'vol': 0.18},
         {'t': 0.7, 'sound': 'step', 'vol': 0.18},
         {'t': 1.1, 'sound': 'step', 'vol': 0.18},
         {'t': 1.5, 'sound': 'step', 'vol': 0.18},
         {'t': 1.9, 'sound': 'step', 'vol': 0.18},
         {'t': 2.22, 'sound': 'twig', 'vol': 0.6},
         {'t': 2.25, 'sound': 'growl', 'vol': 0.4},
         {'t': 2.25, 'shake': [0.25, 0.04]},
         {'t': 2.6, 'sound': 'whoosh', 'vol': 0.6},
         {'t': 2.88, 'sound': 'thud', 'vol': 0.7},
         {'t': 2.88, 'shake': [0.3, 0.05]},
         {'t': 3.0, 'sound': 'creak', 'vol': 0.5},
         {'t': 3.27, 'sound': 'step', 'vol': 0.45},
         {'t': 3.59, 'sound': 'whoosh', 'vol': 0.35},
         {'t': 3.8, 'sound': 'thud', 'vol': 0.3},
         {'t': 3.87, 'sound': 'step', 'vol': 0.45},
         {'t': 4.19, 'sound': 'whoosh', 'vol': 0.35},
         {'t': 4.4, 'sound': 'thud', 'vol': 0.3},
         {'t': 4.47, 'sound': 'step', 'vol': 0.45},
         {'t': 4.79, 'sound': 'whoosh', 'vol': 0.35},
         {'t': 5.0, 'sound': 'thud', 'vol': 0.3},
         {'t': 5.15, 'sound': 'thud', 'vol': 0.5},
         {'t': 5.35, 'sound': 'thud', 'vol': 0.5},
         {'t': 5.75, 'sound': 'step', 'vol': 0.4},
         {'t': 5.6, 'sound': 'boom', 'vol': 0.5},
         {'t': 5.6, 'sound': 'thud', 'vol': 0.8},
         {'t': 5.6, 'shake': [0.35, 0.07]},
         {'t': 6.12, 'sound': 'twig', 'vol': 0.4},
         {'t': 6.5, 'sound': 'owl', 'vol': 0.45},
     ],
    },
    {
     'id': 'belfry',
     'map': 'graveyard',
     'title': 'Die Totenglocke',
     'length': 7.0,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.06, 'x': -1.0, 'y': 0.3}, 'lin'], [1.9, {'z': 1.1, 'x': -0.3, 'y': 0.6}, 'io'], [4.2, {'z': 1.08, 'x': 0.4, 'y': 0.6}, 'io'], [5.3, {'z': 1.16, 'x': 1.6, 'y': 0.9}, 'io'], [7.0, {'z': 1.14, 'x': 1.4, 'y': 0.8}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'gy_eject_belfry_bg.jpg', 'z': -100},
         {'id': 'rope', 'sprite': 'gy_eject_rope.png', 'z': 2, 'pivot': [0.50588, 0.98422], 'sy': 1.41667, 'keys': [[0, {'x': 0.15, 'y': 2.86, 'rot': 0.0}, 'io'], [1.95, {'x': 0.15, 'y': 2.86, 'rot': 0.0}, 'io'], [2.35, {'x': 0.125, 'y': 3.12, 'rot': -5.0}, 'io'], [2.8, {'x': 0.061, 'y': 2.56, 'rot': 6.0}, 'io'], [3.28, {'x': 0.074, 'y': 3.255, 'rot': -7.8}, 'io'], [3.75, {'x': -0.029, 'y': 2.431, 'rot': 9.0}, 'io'], [4.25, {'x': 0.013, 'y': 3.356, 'rot': -10.0}, 'io'], [4.8, {'x': 0.048, 'y': 2.537, 'rot': 6.5}, 'io'], [5.35, {'x': 0.135, 'y': 3.082, 'rot': -4.2}, 'io'], [5.9, {'x': 0.128, 'y': 2.731, 'rot': 2.5}, 'io'], [6.45, {'x': 0.152, 'y': 2.926, 'rot': -1.2}, 'io'], [7.0, {'x': 0.15, 'y': 2.86, 'rot': 0.0}, 'io']], 'wobble': [{'p': 'rot', 'amp': 2.5, 'f': 0.9}], 'sx': 1.41667},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.5, 'sx': 1.1, 'sy': 0.22, 'tint': '#000000', 'a': 0.5, 's': 1.7969},
         {'id': 'moonglow', 'sprite': 'villa_eject_glow.png', 'z': -96, 'sx': 1.8, 'sy': 1.8, 'tint': '#c8dcf4', 'x': 3.9, 'y': 1.7, 'a': 0.26, 'flicker': {'amp': 0.2, 'f': 0.3}, 's': 1.7969},
         {'id': 'lantern', 'sprite': 'villa_eject_glow.png', 'z': -90, 'sx': 2.4, 'sy': 2.2, 'tint': '#ffc274', 'x': -4.5, 'y': 0.68, 'a': 0.34, 'flicker': {'amp': 0.3, 'f': 5}, 's': 1.7969},
         {'id': 'pumpGlow', 'sprite': 'villa_eject_glow.png', 'z': -89, 'sx': 1.4, 'sy': 0.9, 'tint': '#ff9a3a', 'x': -3.55, 'y': -0.82, 'a': 0.34, 'flicker': {'amp': 0.38, 'f': 3.7}, 's': 1.7969},
         {'id': 'bellShade', 'z': -70, 'sprite': 'gy_eject_bell.png', 'pivot': [0.50142, 0.92594], 's': 1.296, 'x': -1.05, 'y': 2.7, 'tint': '#05060f', 'a': 0.3, 'keys': [[0.02, {'rot': 0}, 'io'], [1.97, {'rot': 0}, 'io'], [2.37, {'rot': 20}, 'io'], [2.82, {'rot': -24}, 'io'], [3.3, {'rot': 31}, 'io'], [3.77, {'rot': -36}, 'io'], [4.27, {'rot': 40}, 'io'], [4.82, {'rot': -26}, 'io'], [5.37, {'rot': 17}, 'io'], [5.92, {'rot': -10}, 'io'], [6.47, {'rot': 5}, 'io'], [7.0, {'rot': 0}, 'io']]},
         {'id': 'bell', 'z': -20, 'sprite': 'gy_eject_bell.png', 'pivot': [0.50142, 0.92594], 's': 1.23427, 'x': -0.6, 'y': 2.92, 'keys': [[0, {'rot': 0}, 'io'], [1.95, {'rot': 0}, 'io'], [2.35, {'rot': 20}, 'io'], [2.8, {'rot': -24}, 'io'], [3.28, {'rot': 31}, 'io'], [3.75, {'rot': -36}, 'io'], [4.25, {'rot': 40}, 'io'], [4.8, {'rot': -26}, 'io'], [5.35, {'rot': 17}, 'io'], [5.9, {'rot': -10}, 'io'], [6.45, {'rot': 5}, 'io'], [7.0, {'rot': 0}, 'io']]},
         {'id': 'clapper', 'z': -21, 'sprite': 'gy_eject_clapper.png', 'pivot': [0.5082, 2.14783], 's': 1.2449, 'x': 0, 'y': 0, 'parent': 'bell', 'keys': [[0, {'rot': 0}, 'io'], [1.95, {'rot': 0}, 'io'], [2.25, {'rot': -3.0}, 'in'], [2.35, {'rot': 12.0}, 'in'], [2.41, {'rot': 8.64}, 'out'], [2.7, {'rot': 3.5}, 'in'], [2.8, {'rot': -14}, 'in'], [2.86, {'rot': -10.08}, 'out'], [3.18, {'rot': -3.5}, 'in'], [3.28, {'rot': 14}, 'in'], [3.34, {'rot': 10.08}, 'out'], [3.65, {'rot': 3.5}, 'in'], [3.75, {'rot': -14}, 'in'], [3.81, {'rot': -10.08}, 'out'], [4.15, {'rot': -3.5}, 'in'], [4.25, {'rot': 14}, 'in'], [4.31, {'rot': 10.08}, 'out'], [4.7, {'rot': 3.5}, 'in'], [4.8, {'rot': -14}, 'in'], [4.86, {'rot': -10.08}, 'out'], [5.25, {'rot': -2.55}, 'in'], [5.35, {'rot': 10.2}, 'in'], [5.41, {'rot': 7.344}, 'out'], [5.8, {'rot': 1.5}, 'in'], [5.9, {'rot': -6.0}, 'in'], [5.96, {'rot': -4.32}, 'out'], [6.35, {'rot': -0.75}, 'in'], [6.45, {'rot': 3.0}, 'in'], [6.51, {'rot': 2.16}, 'out'], [6.9, {'rot': -0.0}, 'in'], [7.0, {'rot': 0.0}, 'in'], [7.0, {'rot': 0.0}, 'out']]},
         {'id': 'crow0', 'z': -60, 'sx': 1, 'keys': [[0, {'x': 2.0, 'y': -0.93, 'sy': 1}, 'hold'], [2.3, {'y': -0.93, 'sy': 1}, 'hold'], [2.39, {'sy': 0.8}, 'out'], [2.42, {'sy': 1.1}, 'in']]},
         {'id': 'crowS0', 'z': -60, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'crow0', 'keys': [[0, {'a': 1}, 'hold'], [0.9, {'a': 0}, 'hold'], [1.5, {'a': 1}, 'hold'], [2.0, {'a': 0}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.5, 'f': 0.7}]},
         {'id': 'crowL0', 'z': -60, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'crow0', 'keys': [[0, {'a': 0}, 'hold'], [0.9, {'a': 1}, 'hold'], [1.5, {'a': 0}, 'hold']]},
         {'id': 'crowC0', 'z': -60, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'crow0', 'keys': [[0, {'a': 0}, 'hold'], [2.0, {'a': 1}, 'hold'], [2.42, {'a': 0}, 'hold']]},
         {'id': 'crowF0', 'z': -60, 'keys': [[2.42, {'x': 2.0, 'y': -0.55, 's': 1, 'rot': 24}, 'hold'], [3.82, {'x': 5.8, 'y': 3.2, 's': 0.45, 'rot': 8, 'arc': 0.4}, 'in']]},
         {'id': 'crowW00', 'z': -60, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'crowF0', 'keys': [[0, {'a': 0}, 'hold'], [2.42, {'a': 1}, 'hold'], [2.474, {'a': 0}, 'hold'], [2.637, {'a': 1}, 'hold'], [2.692, {'a': 0}, 'hold'], [2.855, {'a': 1}, 'hold'], [2.909, {'a': 0}, 'hold'], [3.072, {'a': 1}, 'hold'], [3.127, {'a': 0}, 'hold'], [3.29, {'a': 1}, 'hold'], [3.344, {'a': 0}, 'hold'], [3.507, {'a': 1}, 'hold'], [3.561, {'a': 0}, 'hold'], [3.724, {'a': 1}, 'hold'], [3.779, {'a': 0}, 'hold']]},
         {'id': 'crowW01', 'z': -60, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'crowF0', 'keys': [[0, {'a': 0}, 'hold'], [2.474, {'a': 1}, 'hold'], [2.529, {'a': 0}, 'hold'], [2.583, {'a': 1}, 'hold'], [2.637, {'a': 0}, 'hold'], [2.692, {'a': 1}, 'hold'], [2.746, {'a': 0}, 'hold'], [2.8, {'a': 1}, 'hold'], [2.855, {'a': 0}, 'hold'], [2.909, {'a': 1}, 'hold'], [2.963, {'a': 0}, 'hold'], [3.018, {'a': 1}, 'hold'], [3.072, {'a': 0}, 'hold'], [3.127, {'a': 1}, 'hold'], [3.181, {'a': 0}, 'hold'], [3.235, {'a': 1}, 'hold'], [3.29, {'a': 0}, 'hold'], [3.344, {'a': 1}, 'hold'], [3.398, {'a': 0}, 'hold'], [3.453, {'a': 1}, 'hold'], [3.507, {'a': 0}, 'hold'], [3.561, {'a': 1}, 'hold'], [3.616, {'a': 0}, 'hold'], [3.67, {'a': 1}, 'hold'], [3.724, {'a': 0}, 'hold'], [3.779, {'a': 1}, 'hold'], [3.833, {'a': 0}, 'hold']]},
         {'id': 'crowW02', 'z': -60, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'crowF0', 'keys': [[0, {'a': 0}, 'hold'], [2.529, {'a': 1}, 'hold'], [2.583, {'a': 0}, 'hold'], [2.746, {'a': 1}, 'hold'], [2.8, {'a': 0}, 'hold'], [2.963, {'a': 1}, 'hold'], [3.018, {'a': 0}, 'hold'], [3.181, {'a': 1}, 'hold'], [3.235, {'a': 0}, 'hold'], [3.398, {'a': 1}, 'hold'], [3.453, {'a': 0}, 'hold'], [3.616, {'a': 1}, 'hold'], [3.67, {'a': 0}, 'hold'], [3.833, {'a': 1}, 'hold'], [3.87, {'a': 0}, 'hold']]},
         {'id': 'crow1', 'z': -60, 'sx': -1, 'keys': [[0, {'x': 3.75, 'y': -0.93, 'sy': 1}, 'hold'], [2.38, {'y': -0.93, 'sy': 1}, 'hold'], [2.47, {'sy': 0.8}, 'out'], [2.5, {'sy': 1.1}, 'in']]},
         {'id': 'crowS1', 'z': -60, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'crow1', 'keys': [[0, {'a': 1}, 'hold'], [1.3, {'a': 0}, 'hold'], [2.06, {'a': 1}, 'hold'], [2.2, {'a': 0}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.5, 'f': 1.0}]},
         {'id': 'crowL1', 'z': -60, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'crow1', 'keys': [[0, {'a': 0}, 'hold'], [1.3, {'a': 1}, 'hold'], [2.06, {'a': 0}, 'hold']]},
         {'id': 'crowC1', 'z': -60, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'crow1', 'keys': [[0, {'a': 0}, 'hold'], [2.2, {'a': 1}, 'hold'], [2.5, {'a': 0}, 'hold']]},
         {'id': 'crowF1', 'z': -60, 'keys': [[2.5, {'x': 3.75, 'y': -0.55, 's': 1, 'rot': 24}, 'hold'], [3.9, {'x': 6.5, 'y': 2.4, 's': 0.45, 'rot': 8, 'arc': 0.4}, 'in']]},
         {'id': 'crowW10', 'z': -60, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'crowF1', 'keys': [[0, {'a': 0}, 'hold'], [2.5, {'a': 1}, 'hold'], [2.547, {'a': 0}, 'hold'], [2.689, {'a': 1}, 'hold'], [2.736, {'a': 0}, 'hold'], [2.877, {'a': 1}, 'hold'], [2.925, {'a': 0}, 'hold'], [3.066, {'a': 1}, 'hold'], [3.113, {'a': 0}, 'hold'], [3.255, {'a': 1}, 'hold'], [3.302, {'a': 0}, 'hold'], [3.443, {'a': 1}, 'hold'], [3.491, {'a': 0}, 'hold'], [3.632, {'a': 1}, 'hold'], [3.679, {'a': 0}, 'hold'], [3.821, {'a': 1}, 'hold'], [3.868, {'a': 0}, 'hold']]},
         {'id': 'crowW11', 'z': -60, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'crowF1', 'keys': [[0, {'a': 0}, 'hold'], [2.547, {'a': 1}, 'hold'], [2.594, {'a': 0}, 'hold'], [2.642, {'a': 1}, 'hold'], [2.689, {'a': 0}, 'hold'], [2.736, {'a': 1}, 'hold'], [2.783, {'a': 0}, 'hold'], [2.83, {'a': 1}, 'hold'], [2.877, {'a': 0}, 'hold'], [2.925, {'a': 1}, 'hold'], [2.972, {'a': 0}, 'hold'], [3.019, {'a': 1}, 'hold'], [3.066, {'a': 0}, 'hold'], [3.113, {'a': 1}, 'hold'], [3.16, {'a': 0}, 'hold'], [3.208, {'a': 1}, 'hold'], [3.255, {'a': 0}, 'hold'], [3.302, {'a': 1}, 'hold'], [3.349, {'a': 0}, 'hold'], [3.396, {'a': 1}, 'hold'], [3.443, {'a': 0}, 'hold'], [3.491, {'a': 1}, 'hold'], [3.538, {'a': 0}, 'hold'], [3.585, {'a': 1}, 'hold'], [3.632, {'a': 0}, 'hold'], [3.679, {'a': 1}, 'hold'], [3.726, {'a': 0}, 'hold'], [3.774, {'a': 1}, 'hold'], [3.821, {'a': 0}, 'hold'], [3.868, {'a': 1}, 'hold'], [3.915, {'a': 0}, 'hold']]},
         {'id': 'crowW12', 'z': -60, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'crowF1', 'keys': [[0, {'a': 0}, 'hold'], [2.594, {'a': 1}, 'hold'], [2.642, {'a': 0}, 'hold'], [2.783, {'a': 1}, 'hold'], [2.83, {'a': 0}, 'hold'], [2.972, {'a': 1}, 'hold'], [3.019, {'a': 0}, 'hold'], [3.16, {'a': 1}, 'hold'], [3.208, {'a': 0}, 'hold'], [3.349, {'a': 1}, 'hold'], [3.396, {'a': 0}, 'hold'], [3.538, {'a': 1}, 'hold'], [3.585, {'a': 0}, 'hold'], [3.726, {'a': 1}, 'hold'], [3.774, {'a': 0}, 'hold'], [3.915, {'a': 1}, 'hold'], [3.95, {'a': 0}, 'hold']]},
     ],
     'player': {'hide': 5.6, 'keys': [[0, {'x': -6.6, 'y': -0.75, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'a': 1, 'flip': 1}, 'lin'], [1.75, {'x': 0.45}, 'out'], [1.85, {'y': -0.63}, 'out'], [1.95, {'y': -0.75}, 'in'], [2.35, {'x': 0.45, 'y': -0.46385, 'sy': 1.0, 'sx': 1.0, 'rot': -6}, 'io'], [2.8, {'x': 0.45, 'y': -0.75, 'sy': 0.86, 'sx': 1.1, 'rot': 4}, 'io'], [3.28, {'x': 0.45, 'y': -0.31567, 'sy': 1.0, 'sx': 1.0, 'rot': -6}, 'io'], [3.75, {'x': 0.45, 'y': -0.75, 'sy': 0.86, 'sx': 1.1, 'rot': 4}, 'io'], [4.2, {'x': 0.45, 'y': -0.15, 'sx': 0.92, 'sy': 1.12, 'rot': -10}, 'in'], [4.8, {'x': 2.7, 'y': 1.35, 's': 0.42, 'sx': 1, 'sy': 1, 'rot': -420, 'arc': 0.55}, 'out'], [5.4, {'x': 3.9, 'y': 1.75, 's': 0.1, 'rot': -760}, 'in'], [5.45, {'a': 1}, 'hold'], [5.57, {'a': 0}, 'lin']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 1.75}, {'p': 'rot', 'amp': 4, 'f': 3, 't0': 2.0, 't1': 4.1}]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -50, 't0': 0, 't1': 7.0, 'rate': 4, 'area': [-5, -1.2, 1.2, 2.6], 'vel': [-0.06, -0.08, 0.06, 0.02], 'life': [3, 5], 'size': [0.03, 0.06], 'tint': '#e8d8b8', 'a': 0.45},
         {'sprite': 'villa_eject_px.png', 'z': 8, 'burst': 2.35, 'n': 9, 'area': [-3.0, 2.9, 1.6, 3.05], 'vel': [-0.2, -0.6, 0.2, -0.2], 'acc': [0, -2.2], 'life': [1.2, 2.0], 'size': [0.02, 0.05], 'tint': '#9a8a74', 'a': 0.8},
         {'sprite': 'villa_eject_px.png', 'z': 8, 'burst': 2.8, 'n': 6, 'area': [-3.0, 2.9, 1.6, 3.05], 'vel': [-0.2, -0.6, 0.2, -0.2], 'acc': [0, -2.2], 'life': [1.2, 2.0], 'size': [0.02, 0.05], 'tint': '#9a8a74', 'a': 0.8},
         {'sprite': 'villa_eject_px.png', 'z': 8, 'burst': 3.28, 'n': 9, 'area': [-3.0, 2.9, 1.6, 3.05], 'vel': [-0.2, -0.6, 0.2, -0.2], 'acc': [0, -2.2], 'life': [1.2, 2.0], 'size': [0.02, 0.05], 'tint': '#9a8a74', 'a': 0.8},
         {'sprite': 'villa_eject_px.png', 'z': 8, 'burst': 3.75, 'n': 6, 'area': [-3.0, 2.9, 1.6, 3.05], 'vel': [-0.2, -0.6, 0.2, -0.2], 'acc': [0, -2.2], 'life': [1.2, 2.0], 'size': [0.02, 0.05], 'tint': '#9a8a74', 'a': 0.8},
         {'sprite': 'villa_eject_px.png', 'z': 8, 'burst': 4.25, 'n': 9, 'area': [-3.0, 2.9, 1.6, 3.05], 'vel': [-0.2, -0.6, 0.2, -0.2], 'acc': [0, -2.2], 'life': [1.2, 2.0], 'size': [0.02, 0.05], 'tint': '#9a8a74', 'a': 0.8},
         {'sprite': 'villa_eject_px.png', 'z': 8, 'burst': 4.8, 'n': 6, 'area': [-3.0, 2.9, 1.6, 3.05], 'vel': [-0.2, -0.6, 0.2, -0.2], 'acc': [0, -2.2], 'life': [1.2, 2.0], 'size': [0.02, 0.05], 'tint': '#9a8a74', 'a': 0.8},
         {'sprite': 'villa_eject_leaf.png', 'z': 9, 't0': 2.6, 't1': 4.6, 'rate': 3, 'area': [1.6, 0.5, 4.2, 1.6], 'vel': [-0.3, -0.25, 0.3, -0.05], 'drag': 0.6, 'life': [2.0, 3.0], 'size': [0.08, 0.13], 'spin': [-160, 160], 'tint': '#1c1c24', 'a': 0.9},
         {'sprite': 'villa_eject_leaf.png', 'z': -58, 'burst': 2.46, 'n': 6, 'area': [1.8, -0.7, 3.9, -0.3], 'vel': [-0.8, 0.3, 0.8, 1.2], 'acc': [0, -0.9], 'drag': 1.2, 'life': [1.3, 2.0], 'size': [0.09, 0.14], 'spin': [-240, 240], 'rot': [0, 360], 'tint': '#2a2d44', 'a': 1},
         {'sprite': 'villa_eject_px.png', 'z': -45, 't0': 0, 't1': 7, 'rate': 2.5, 'area': [1.4, -0.8, 4.4, 1.0], 'vel': [-0.05, 0.03, 0.05, 0.12], 'life': [2, 3.5], 'size': [0.02, 0.04], 'tint': '#bfe0ff', 'a': 0.5},
     ],
     'events': [
         {'t': 0.3, 'sound': 'step', 'vol': 0.2},
         {'t': 0.73, 'sound': 'step', 'vol': 0.2},
         {'t': 1.17, 'sound': 'step', 'vol': 0.2},
         {'t': 1.6, 'sound': 'step', 'vol': 0.2},
         {'t': 1.9, 'sound': 'creak', 'vol': 0.4},
         {'t': 2.35, 'sound': 'boom', 'vol': 0.75},
         {'t': 2.37, 'sound': 'chime', 'vol': 0.55},
         {'t': 2.35, 'shake': [0.3, 0.06]},
         {'t': 2.15, 'sound': 'creak', 'vol': 0.3},
         {'t': 2.8, 'sound': 'boom', 'vol': 0.68},
         {'t': 2.82, 'sound': 'chime', 'vol': 0.5},
         {'t': 2.8, 'shake': [0.3, 0.054]},
         {'t': 2.6, 'sound': 'creak', 'vol': 0.3},
         {'t': 3.28, 'sound': 'boom', 'vol': 0.61},
         {'t': 3.3, 'sound': 'chime', 'vol': 0.45},
         {'t': 3.28, 'shake': [0.3, 0.048]},
         {'t': 3.08, 'sound': 'creak', 'vol': 0.3},
         {'t': 3.75, 'sound': 'boom', 'vol': 0.54},
         {'t': 3.77, 'sound': 'chime', 'vol': 0.4},
         {'t': 3.75, 'shake': [0.3, 0.042]},
         {'t': 3.55, 'sound': 'creak', 'vol': 0.3},
         {'t': 4.25, 'sound': 'boom', 'vol': 0.47},
         {'t': 4.27, 'sound': 'chime', 'vol': 0.35},
         {'t': 4.25, 'shake': [0.3, 0.036]},
         {'t': 4.05, 'sound': 'creak', 'vol': 0.3},
         {'t': 4.8, 'sound': 'boom', 'vol': 0.4},
         {'t': 4.82, 'sound': 'chime', 'vol': 0.3},
         {'t': 4.8, 'shake': [0.3, 0.03]},
         {'t': 4.6, 'sound': 'creak', 'vol': 0.3},
         {'t': 5.35, 'sound': 'boom', 'vol': 0.33},
         {'t': 5.37, 'sound': 'chime', 'vol': 0.25},
         {'t': 5.35, 'shake': [0.3, 0.024]},
         {'t': 5.15, 'sound': 'creak', 'vol': 0.3},
         {'t': 5.9, 'sound': 'boom', 'vol': 0.26},
         {'t': 5.92, 'sound': 'chime', 'vol': 0.2},
         {'t': 5.9, 'shake': [0.3, 0.018]},
         {'t': 5.7, 'sound': 'creak', 'vol': 0.3},
         {'t': 2.45, 'sound': 'whoosh', 'vol': 0.5},
         {'t': 4.3, 'sound': 'whoosh', 'vol': 0.9},
         {'t': 4.75, 'sound': 'rush', 'vol': 0.5},
         {'t': 5.5, 'sound': 'pop', 'vol': 0.25},
         {'t': 6.5, 'sound': 'owl', 'vol': 0.4},
     ],
    },
    {
     'id': 'furnace',
     'map': 'graveyard',
     'title': 'Das Krematorium',
     'length': 7.2,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.06, 'x': -1.2, 'y': -0.2}, 'lin'], [1.6, {'z': 1.08, 'x': -0.7, 'y': -0.2}, 'io'], [2.9, {'z': 1.16, 'x': 0.4, 'y': -0.3}, 'io'], [4.3, {'z': 1.12, 'x': 1.2, 'y': 0.15}, 'io'], [5.4, {'z': 1.18, 'x': 0.8, 'y': -0.55}, 'io'], [7.2, {'z': 1.2, 'x': 0.6, 'y': -0.7}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'gy_eject_furnace_bg.jpg', 'z': -100},
         {'id': 'floorGlow', 'sprite': 'villa_eject_glow.png', 'z': -90, 'x': 0.9, 'y': -1.7, 'sx': 5.0, 'sy': 1.1, 'tint': '#ff8a3c', 'keys': [[0, {'a': 0.18}, 'hold'], [1.6, {'a': 0.18}, 'hold'], [1.7, {'a': 0.55}, 'out'], [3.05, {'a': 0.55}, 'hold'], [3.15, {'a': 0.22}, 'in'], [5.3, {'a': 0.22}, 'hold'], [5.7, {'a': 0.4}, 'io'], [7.2, {'a': 0.3}, 'io']], 'flicker': {'amp': 0.25, 'f': 7}, 's': 1.7969},
         {'id': 'ovenGlow', 'sprite': 'villa_eject_glow.png', 'z': -18, 'x': 0.9, 'y': -0.3, 'sx': 1.9, 'sy': 1.6, 'tint': '#ff8a3c', 'keys': [[0, {'a': 0.4}, 'hold'], [1.6, {'a': 0.4}, 'hold'], [1.68, {'a': 0.95}, 'out'], [3.05, {'a': 0.95}, 'hold'], [3.15, {'a': 0.5}, 'in'], [5.3, {'a': 0.5}, 'hold'], [5.7, {'a': 0.75}, 'io'], [7.2, {'a': 0.6}, 'io']], 'flicker': {'amp': 0.3, 'f': 9}, 's': 1.7969},
         {'id': 'slitGlow', 'sprite': 'villa_eject_glow.png', 'z': -9, 'x': 0.95, 'y': -0.62, 'sx': 1.5, 'sy': 0.7, 'tint': '#ff9a40', 'keys': [[0, {'a': 0.25}, 'hold'], [1.6, {'a': 0.25}, 'hold'], [1.62, {'a': 0}, 'hold'], [3.12, {'a': 0}, 'hold'], [3.2, {'a': 0.75}, 'out'], [4.6, {'a': 0.75}, 'hold'], [5.3, {'a': 0.3}, 'io'], [5.35, {'a': 0}, 'hold']], 'flicker': {'amp': 0.35, 'f': 11}, 's': 1.7969},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.5, 'sx': 1.1, 'sy': 0.22, 'tint': '#000000', 'a': 0.4, 's': 1.7969},
         {'id': 'fire', 'z': -17, 'x': 0.9, 'y': -0.98, 'keys': [[0, {'sy': 0.72, 'sx': 0.95}, 'hold'], [1.6, {'sy': 0.72, 'sx': 0.95}, 'hold'], [1.72, {'sy': 1.25, 'sx': 1.05}, 'out'], [1.95, {'sy': 1.0, 'sx': 1}, 'io'], [2.95, {'sy': 1.0, 'sx': 1}, 'hold'], [3.12, {'sy': 1.0}, 'hold'], [3.25, {'sy': 1.12}, 'out'], [4.6, {'sy': 1.12}, 'hold'], [5.3, {'sy': 0.8}, 'io'], [5.6, {'sy': 1.0}, 'out'], [7.2, {'sy': 0.85}, 'io']]},
         {'id': 'f0_0', 'sprite': 'villa_eject_flame.png', 'z': -16, 'x': -0.6, 'y': 0, 'pivot': [0.5, 0.05], 's': 1.375, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.3, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 0}, {'p': 'sx', 'amp': 0.07, 'f': 4.1, 'ph': 0}, {'p': 'rot', 'amp': 3.5, 'f': 1.7, 'ph': 0}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f0_1', 'sprite': 'villa_eject_flame1.png', 'z': -15, 'x': -0.6, 'y': 0, 'pivot': [0.5, 0.05], 's': 1.375, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.45, 'ph': 2.09}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 1}, {'p': 'sx', 'amp': 0.07, 'f': 5.1, 'ph': 2}, {'p': 'rot', 'amp': 3.5, 'f': 2.1, 'ph': 1}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f0_2', 'sprite': 'villa_eject_flame2.png', 'z': -14, 'x': -0.6, 'y': 0, 'pivot': [0.5, 0.05], 's': 1.375, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.6, 'ph': 4.18}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'sx', 'amp': 0.07, 'f': 6.1, 'ph': 4}, {'p': 'rot', 'amp': 3.5, 'f': 2.5, 'ph': 2}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f1_0', 'sprite': 'villa_eject_flame.png', 'z': -15, 'x': -0.22, 'y': 0, 'pivot': [0.5, 0.05], 's': 2.035, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.3, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 0}, {'p': 'sx', 'amp': 0.07, 'f': 4.1, 'ph': 0}, {'p': 'rot', 'amp': 3.5, 'f': 1.7, 'ph': 0}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f1_1', 'sprite': 'villa_eject_flame1.png', 'z': -14, 'x': -0.22, 'y': 0, 'pivot': [0.5, 0.05], 's': 2.035, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.45, 'ph': 2.09}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 1}, {'p': 'sx', 'amp': 0.07, 'f': 5.1, 'ph': 2}, {'p': 'rot', 'amp': 3.5, 'f': 2.1, 'ph': 1}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f1_2', 'sprite': 'villa_eject_flame2.png', 'z': -13, 'x': -0.22, 'y': 0, 'pivot': [0.5, 0.05], 's': 2.035, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.6, 'ph': 4.18}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'sx', 'amp': 0.07, 'f': 6.1, 'ph': 4}, {'p': 'rot', 'amp': 3.5, 'f': 2.5, 'ph': 2}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f2_0', 'sprite': 'villa_eject_flame.png', 'z': -16, 'x': 0.24, 'y': 0, 'pivot': [0.5, 0.05], 's': 2.255, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.3, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 0}, {'p': 'sx', 'amp': 0.07, 'f': 4.1, 'ph': 0}, {'p': 'rot', 'amp': 3.5, 'f': 1.7, 'ph': 0}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f2_1', 'sprite': 'villa_eject_flame1.png', 'z': -15, 'x': 0.24, 'y': 0, 'pivot': [0.5, 0.05], 's': 2.255, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.45, 'ph': 2.09}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 1}, {'p': 'sx', 'amp': 0.07, 'f': 5.1, 'ph': 2}, {'p': 'rot', 'amp': 3.5, 'f': 2.1, 'ph': 1}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f2_2', 'sprite': 'villa_eject_flame2.png', 'z': -14, 'x': 0.24, 'y': 0, 'pivot': [0.5, 0.05], 's': 2.255, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.6, 'ph': 4.18}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'sx', 'amp': 0.07, 'f': 6.1, 'ph': 4}, {'p': 'rot', 'amp': 3.5, 'f': 2.5, 'ph': 2}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f3_0', 'sprite': 'villa_eject_flame.png', 'z': -15, 'x': 0.62, 'y': 0, 'pivot': [0.5, 0.05], 's': 1.485, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.3, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 5.3, 'ph': 0}, {'p': 'sx', 'amp': 0.07, 'f': 4.1, 'ph': 0}, {'p': 'rot', 'amp': 3.5, 'f': 1.7, 'ph': 0}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f3_1', 'sprite': 'villa_eject_flame1.png', 'z': -14, 'x': 0.62, 'y': 0, 'pivot': [0.5, 0.05], 's': 1.485, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.45, 'ph': 2.09}, {'p': 'sy', 'amp': 0.1, 'f': 6.3, 'ph': 1}, {'p': 'sx', 'amp': 0.07, 'f': 5.1, 'ph': 2}, {'p': 'rot', 'amp': 3.5, 'f': 2.1, 'ph': 1}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'f3_2', 'sprite': 'villa_eject_flame2.png', 'z': -13, 'x': 0.62, 'y': 0, 'pivot': [0.5, 0.05], 's': 1.485, 'wobble': [{'p': 'a', 'amp': 0.403, 'f': 2.6, 'ph': 4.18}, {'p': 'sy', 'amp': 0.1, 'f': 7.3, 'ph': 2}, {'p': 'sx', 'amp': 0.07, 'f': 6.1, 'ph': 4}, {'p': 'rot', 'amp': 3.5, 'f': 2.5, 'ph': 2}], 'a': 0.62, 'parent': 'fire'},
         {'id': 'door', 'z': -10, 'sprite': 'gy_eject_door.png', 'pivot': [0.04094, 0.49167], 's': 1.24918, 'x': -0.03, 'y': -0.17, 'keys': [[0, {'a': 1}, 'hold'], [1.66, {'a': 0}, 'hold'], [3.06, {'a': 1}, 'hold'], [5.42, {'a': 0}, 'hold'], [0, {'sx': 1}, 'hold'], [1.58, {'sx': 1}, 'hold'], [1.66, {'sx': 0.4}, 'in'], [3.06, {'sx': 0.4}, 'hold'], [3.12, {'sx': 1.03}, 'in'], [3.18, {'sx': 0.95}, 'out'], [3.25, {'sx': 1}, 'io'], [5.3, {'sx': 1}, 'hold'], [5.42, {'sx': 0.4}, 'in']], 'wobble': [{'p': 'x', 'amp': 0.012, 'f': 21, 't0': 3.3, 't1': 4.6}]},
         {'id': 'doorOpen', 'z': -10, 'sprite': 'gy_eject_door_open.png', 'pivot': [0.98411, 0.55637], 's': 1.38961, 'x': -0.03, 'y': -0.17, 'keys': [[0, {'a': 0}, 'hold'], [1.66, {'a': 1}, 'hold'], [3.06, {'a': 0}, 'hold'], [5.42, {'a': 1}, 'hold'], [1.66, {'sx': 0.5}, 'hold'], [1.74, {'sx': 1.25}, 'out'], [1.86, {'sx': 0.88}, 'io'], [1.98, {'sx': 1.05}, 'io'], [2.1, {'sx': 1}, 'io'], [2.98, {'sx': 1}, 'hold'], [3.06, {'sx': 0.55}, 'in'], [5.42, {'sx': 0.55}, 'hold'], [5.62, {'sx': 1.12}, 'out'], [5.82, {'sx': 1}, 'io']]},
         {'id': 'needle', 'z': -8, 'sprite': 'gy_eject_needle.png', 'pivot': [0.27042, 0.49167], 's': 1.0, 'x': 2.8, 'y': 1.4, 'keys': [[0, {'rot': 150}, 'hold'], [1.6, {'rot': 150}, 'hold'], [2.0, {'rot': 95}, 'out'], [3.15, {'rot': 95}, 'hold'], [3.6, {'rot': -15}, 'out'], [4.6, {'rot': -15}, 'hold'], [5.4, {'rot': 60}, 'io'], [7.2, {'rot': 110}, 'io']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 13, 't0': 3.5, 't1': 4.7}]},
         {'id': 'urn', 'z': -6, 'sprite': 'gy_eject_urn.png', 'pivot': [0.50083, 0.03902], 'keys': [[0, {'x': 1.0, 'y': -0.8, 's': 0.444, 'sx': 1, 'sy': 1, 'a': 0, 'rot': 0}, 'hold'], [5.6, {'a': 0}, 'hold'], [5.62, {'a': 1}, 'hold'], [6.0, {'x': 0.35, 'y': -1.5, 's': 0.925, 'arc': 0.55, 'rot': -12}, 'in'], [6.07, {'sx': 1.15, 'sy': 0.82, 'rot': 0}, 'out'], [6.2, {'sx': 1, 'sy': 1}, 'io'], [6.35, {'rot': 6}, 'io'], [6.5, {'rot': -3}, 'io'], [6.65, {'rot': 0}, 'io']]},
         {'id': 'shelfGlow', 'sprite': 'villa_eject_glow.png', 'z': -88, 'sx': 1.5, 'sy': 1.4, 'tint': '#ffc070', 'x': -3.35, 'y': 1.02, 'a': 0.26, 'flicker': {'amp': 0.34, 'f': 5.1}, 's': 1.7969},
         {'id': 'moonGlow', 'sprite': 'villa_eject_glow.png', 'z': -95, 'sx': 1.3, 'sy': 1.3, 'tint': '#c8dcf4', 'x': 4.98, 'y': 1.72, 'a': 0.22, 'flicker': {'amp': 0.2, 'f': 0.3}, 's': 1.7969},
     ],
     'player': {'hide': 3.02, 'keys': [[0, {'x': -6.6, 'y': -0.75, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'a': 1, 'flip': 1}, 'lin'], [1.5, {'x': -2.3}, 'out'], [1.66, {'sx': 1, 'sy': 1}, 'hold'], [1.74, {'sx': 0.88, 'sy': 1.15, 'rot': 8}, 'out'], [1.9, {'sx': 1, 'sy': 1, 'rot': -6}, 'io'], [2.62, {'x': -0.35, 'y': -0.75, 'rot': -22, 'sx': 1.12, 'sy': 0.92}, 'in'], [3.0, {'x': 0.9, 'y': -0.25, 's': 0.3, 'sx': 1, 'sy': 1, 'rot': -400, 'arc': 0.3}, 'in'], [2.86, {'a': 1}, 'hold'], [3.0, {'a': 0}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 1.5}, {'p': 'x', 'amp': 0.03, 'f': 15, 't0': 1.9, 't1': 2.6}]},
     'emitters': [
         {'sprite': 'villa_eject_flame.png', 'z': -12, 't0': 0, 't1': 7.2, 'rate': 12, 'area': [0.2, -0.85, 1.6, -0.6], 'vel': [-0.1, 0.7, 0.1, 1.3], 'grow': -0.9, 'life': [0.45, 0.75], 'size': [0.25, 0.42], 'rot': [-12, 12], 'a': 0.9, 'fade': [0.1, 0.4]},
         {'sprite': 'villa_eject_mote.png', 'z': -40, 't0': 0, 't1': 7.2, 'rate': 4, 'area': [-0.1, -1.0, 1.9, 0.3], 'vel': [-0.15, 0.15, 0.15, 0.45], 'life': [2, 3.5], 'size': [0.03, 0.06], 'tint': '#ffae60', 'a': 0.7},
         {'sprite': 'villa_eject_streak.png', 'z': 6, 't0': 1.75, 't1': 3.0, 'rate': 40, 'area': [-5.4, -1.2, -0.6, 1.6], 'vel': [3.5, -0.4, 6.0, 0.3], 'life': [0.3, 0.5], 'size': [0.18, 0.32], 'tint': '#d8b890', 'a': 0.35, 'stretch': True, 'fade': [0.05, 0.1]},
         {'sprite': 'villa_eject_leaf.png', 'z': 7, 't0': 1.8, 't1': 2.9, 'rate': 10, 'area': [-5.2, -1.2, -1.0, 0.0], 'vel': [2.5, 0.0, 4.5, 0.8], 'drag': 0.3, 'life': [0.6, 1.0], 'size': [0.08, 0.14], 'spin': [-500, 500], 'tint': '#3a3430', 'a': 0.9},
         {'sprite': 'villa_eject_px.png', 'z': -11, 'burst': 1.66, 'n': 18, 'area': [0.3, -0.6, 1.5, 0.3], 'vel': [-2.4, 0.2, 2.4, 2.8], 'acc': [0, -3], 'life': [0.4, 0.9], 'size': [0.03, 0.06], 'tint': '#ffc070', 'a': 1.0},
         {'sprite': 'villa_eject_px.png', 'z': -7, 't0': 3.2, 't1': 4.6, 'rate': 16, 'area': [0.4, -0.4, 1.5, 0.1], 'vel': [-0.5, 0.4, 0.5, 1.4], 'acc': [0, -1.5], 'life': [0.4, 0.8], 'size': [0.025, 0.05], 'tint': '#ffb050', 'a': 1.0},
         {'sprite': 'villa_eject_puff.png', 'z': -5, 'burst': 3.12, 'n': 6, 'area': [-0.1, -1.0, 1.9, 0.6], 'vel': [-0.7, -0.2, 0.7, 0.4], 'drag': 1.6, 'life': [0.6, 1.0], 'size': [0.35, 0.6], 'grow': 0.6, 'tint': '#8a7478', 'a': 0.35},
         {'sprite': 'villa_eject_puff.png', 'z': -5, 'burst': 6.02, 'n': 4, 'area': [0.1, -1.55, 0.6, -1.45], 'vel': [-0.4, 0.1, 0.4, 0.4], 'drag': 1.6, 'life': [0.6, 1.0], 'size': [0.25, 0.4], 'grow': 0.6, 'tint': '#b0a4a8', 'a': 0.35},
         {'sprite': 'villa_eject_puff.png', 'z': -4, 't0': 6.2, 't1': 7.2, 'rate': 3, 'area': [0.32, -0.72, 0.4, -0.68], 'vel': [-0.05, 0.25, 0.05, 0.45], 'drag': 0.4, 'life': [1.2, 1.8], 'size': [0.12, 0.18], 'grow': 0.9, 'tint': '#d8dce8', 'a': 0.3},
     ],
     'events': [
         {'t': 0.2, 'sound': 'step', 'vol': 0.2},
         {'t': 0.6, 'sound': 'step', 'vol': 0.2},
         {'t': 1.0, 'sound': 'step', 'vol': 0.2},
         {'t': 1.4, 'sound': 'step', 'vol': 0.2},
         {'t': 1.6, 'sound': 'slam', 'vol': 0.8},
         {'t': 1.62, 'sound': 'fire', 'vol': 0.8},
         {'t': 1.62, 'flash': ['#ffb070', 0.45, 0.35]},
         {'t': 1.62, 'shake': [0.35, 0.06]},
         {'t': 1.85, 'sound': 'rush', 'vol': 0.8},
         {'t': 2.4, 'sound': 'whoosh', 'vol': 0.6},
         {'t': 2.85, 'sound': 'whoosh', 'vol': 0.9},
         {'t': 3.12, 'sound': 'slam', 'vol': 1.0},
         {'t': 3.12, 'shake': [0.4, 0.08]},
         {'t': 3.2, 'sound': 'fire', 'vol': 0.9},
         {'t': 3.6, 'sound': 'sizzle', 'vol': 0.4},
         {'t': 4.1, 'sound': 'fire', 'vol': 0.6},
         {'t': 3.6, 'sound': 'click', 'vol': 0.4},
         {'t': 4.6, 'sound': 'click', 'vol': 0.3},
         {'t': 5.3, 'sound': 'creak', 'vol': 0.7},
         {'t': 6.0, 'sound': 'clack', 'vol': 0.7},
         {'t': 6.1, 'sound': 'pop', 'vol': 0.25},
     ],
    },
    {
     'id': 'crypt',
     'map': 'graveyard',
     'title': 'Die Gruft',
     'length': 7.2,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.06, 'x': -1.2, 'y': -0.1}, 'lin'], [2.0, {'z': 1.1, 'x': -0.5, 'y': -0.2}, 'io'], [3.3, {'z': 1.16, 'x': 0.1, 'y': -0.35}, 'io'], [5.2, {'z': 1.12, 'x': 0.4, 'y': -0.2}, 'io'], [7.2, {'z': 1.16, 'x': 0.5, 'y': 0.1}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'gy_eject_crypt_bg.jpg', 'z': -100},
         {'id': 'beamGlow', 'sprite': 'villa_eject_glow.png', 'z': -95, 'x': 0.6, 'y': -0.6, 'sx': 2.6, 'sy': 2.2, 'tint': '#a8bce8', 'a': 0.22, 'flicker': {'amp': 0.15, 'f': 0.4}, 's': 1.7969},
         {'id': 'cglow0', 'sprite': 'villa_eject_glow.png', 'z': -60, 'x': -3.6, 'y': 0.5, 'sx': 2.2, 'sy': 2.1, 'tint': '#ffc274', 'keys': [[0, {'a': 0.5}, 'io'], [5.3, {'a': 0.5}, 'hold'], [5.5, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 6}, 's': 1.7969},
         {'id': 'cglow1', 'sprite': 'villa_eject_glow.png', 'z': -60, 'x': 4.4, 'y': 0.5, 'sx': 2.2, 'sy': 2.1, 'tint': '#ffc274', 'keys': [[0, {'a': 0.5}, 'io'], [5.6, {'a': 0.5}, 'hold'], [5.8, {'a': 0}, 'in']], 'flicker': {'amp': 0.3, 'f': 7}, 's': 1.7969},
         {'id': 'dark', 'sprite': 'villa_eject_px.png', 'z': 30, 's': 100, 'tint': '#000000', 'keys': [[0, {'a': 0}, 'hold'], [5.55, {'a': 0}, 'hold'], [5.9, {'a': 0.55}, 'in']]},
         {'id': 'winGlow', 'sprite': 'villa_eject_glow.png', 'z': 31, 'x': 0.5, 'y': 2.0, 'sx': 2.2, 'sy': 2.8, 'tint': '#8fa8e0', 'keys': [[0, {'a': 0}, 'hold'], [5.55, {'a': 0}, 'hold'], [5.9, {'a': 0.25}, 'io']], 'flicker': {'amp': 0.15, 'f': 0.5}, 's': 1.7969},
         {'id': 'pshadow', 'sprite': 'villa_eject_glow.png', 'parent': 'player', 'z': -1, 'y': -0.5, 'sx': 1.1, 'sy': 0.22, 'tint': '#000000', 'a': 0.4, 's': 1.7969},
         {'id': 'sarcBack', 'z': -8, 'sprite': 'gy_eject_sarc_back.png', 'pivot': [0.49474, -0.00485], 's': 1.38889, 'x': 0.5, 'y': -1.5},
         {'id': 'sarc', 'z': 2, 'sprite': 'gy_eject_sarc.png', 'pivot': [0.49242, 0.1086], 's': 1.08642, 'x': 0.5, 'y': -1.5},
         {'id': 'arm', 'z': 1, 'sprite': 'gy_eject_mummy_arm.png', 'pivot': [0.07602, 0.60769], 's': 1.19164, 'x': 0.05, 'y': -0.5, 'keys': [[0, {'a': 0, 'sx': -0.3, 'sy': 1, 'rot': -80}, 'hold'], [2.16, {'a': 1}, 'hold'], [2.32, {'sx': -0.95, 'rot': -30}, 'out'], [2.46, {'sx': -1.0, 'rot': -6}, 'back'], [2.46, {'a': 0}, 'hold'], [2.6, {'rot': -6}, 'hold'], [3.0, {'sx': -0.75, 'rot': -70}, 'io'], [3.3, {'sx': -0.3, 'rot': -95}, 'in']], 'wobble': [{'p': 'rot', 'amp': 3, 'f': 5, 't0': 2.3, 't1': 2.6}]},
         {'id': 'armGrip', 'z': 1, 'sprite': 'gy_eject_mummy_grip.png', 'pivot': [0.08307, 0.67521], 's': 1.19011, 'x': 0.05, 'y': -0.5, 'keys': [[0, {'a': 0, 'sx': -0.3, 'sy': 1, 'rot': -80}, 'hold'], [2.32, {'sx': -0.95, 'rot': -30}, 'out'], [2.46, {'sx': -1.0, 'rot': -6}, 'back'], [2.46, {'a': 1}, 'hold'], [2.6, {'rot': -6}, 'hold'], [3.0, {'sx': -0.75, 'rot': -70}, 'io'], [3.3, {'sx': -0.3, 'rot': -95}, 'in'], [3.35, {'a': 0}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 3, 'f': 5, 't0': 2.3, 't1': 2.6}]},
         {'id': 'lid', 'z': 4, 'sprite': 'gy_eject_sarc_lid.png', 'pivot': [0.50556, 0.21898], 's': 1.16379, 'keys': [[0, {'x': 2.98, 'y': -0.12, 'rot': 80}, 'hold'], [3.7, {'x': 2.98, 'y': -0.12, 'rot': 80}, 'hold'], [3.85, {'x': 2.86, 'y': 0.0, 'rot': 76}, 'out'], [4.45, {'x': 1.2, 'y': 0.3, 'rot': 4}, 'io'], [4.8, {'x': 0.9, 'y': -0.33, 'rot': 0}, 'in'], [5.15, {'x': 0.5, 'y': -0.33}, 'out'], [5.2, {'x': 0.5}, 'hold']], 'wobble': [{'p': 'y', 'amp': 0.04, 'f': 2.5, 't0': 3.85, 't1': 4.45}]},
         {'id': 'floorBeam', 'sprite': 'villa_eject_glow.png', 'z': -94, 'sx': 3.0, 'sy': 0.9, 'tint': '#b8c8ff', 'x': 0.6, 'y': -1.65, 'a': 0.2, 'flicker': {'amp': 0.15, 'f': 0.4}, 's': 1.7969},
         {'id': 'eyeGlow', 'sprite': 'villa_eject_glow.png', 'z': 32, 'sx': 0.8, 'sy': 0.5, 'tint': '#ff3a2a', 'x': 0.58, 'y': 0.59, 'keys': [[0, {'a': 0}, 'hold'], [6.15, {'a': 0}, 'hold'], [6.3, {'a': 0.5}, 'out']], 'flicker': {'amp': 0.25, 'f': 3}, 's': 1.7969},
         {'id': 'eye0', 'sprite': 'villa_eject_mote.png', 'z': 33, 'x': 0.504, 'y': 0.59, 's': 0.52, 'tint': '#ff5a38', 'keys': [[0, {'a': 0, 'sy': 0.1}, 'hold'], [6.15, {'a': 0, 'sy': 0.1}, 'hold'], [6.2, {'a': 1}, 'hold'], [6.32, {'sy': 1}, 'out'], [6.9, {'sy': 1}, 'hold'], [6.95, {'sy': 0.1}, 'in'], [7.02, {'sy': 1}, 'out']]},
         {'id': 'eyeC0', 'sprite': 'villa_eject_mote.png', 'z': 34, 'x': 0.504, 'y': 0.59, 's': 0.26, 'tint': '#ffe0a0', 'keys': [[0, {'a': 0, 'sy': 0.1}, 'hold'], [6.15, {'a': 0, 'sy': 0.1}, 'hold'], [6.2, {'a': 1}, 'hold'], [6.32, {'sy': 1}, 'out'], [6.9, {'sy': 1}, 'hold'], [6.95, {'sy': 0.1}, 'in'], [7.02, {'sy': 1}, 'out']]},
         {'id': 'eye1', 'sprite': 'villa_eject_mote.png', 'z': 33, 'x': 0.656, 'y': 0.59, 's': 0.52, 'tint': '#ff5a38', 'keys': [[0, {'a': 0, 'sy': 0.1}, 'hold'], [6.15, {'a': 0, 'sy': 0.1}, 'hold'], [6.2, {'a': 1}, 'hold'], [6.32, {'sy': 1}, 'out'], [6.9, {'sy': 1}, 'hold'], [6.95, {'sy': 0.1}, 'in'], [7.02, {'sy': 1}, 'out']]},
         {'id': 'eyeC1', 'sprite': 'villa_eject_mote.png', 'z': 34, 'x': 0.656, 'y': 0.59, 's': 0.26, 'tint': '#ffe0a0', 'keys': [[0, {'a': 0, 'sy': 0.1}, 'hold'], [6.15, {'a': 0, 'sy': 0.1}, 'hold'], [6.2, {'a': 1}, 'hold'], [6.32, {'sy': 1}, 'out'], [6.9, {'sy': 1}, 'hold'], [6.95, {'sy': 0.1}, 'in'], [7.02, {'sy': 1}, 'out']]},
         {'id': 'cflame0', 'sprite': 'villa_eject_candlelight.png', 'z': -58, 'x': -3.6, 'y': 0.33, 'pivot': [0.5, 0.03], 's': 0.92, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 6.1, 'ph': 0.0}, {'p': 'sy', 'amp': 0.1, 'f': 8.3, 'ph': 0.0}, {'p': 'rot', 'amp': 5, 'f': 2.7, 'ph': 0.0}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 4.8, 't1': 5.3, 'ph': 0.0}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [5.2, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [5.27, {'sx': 1.6, 'sy': 0.4}, 'out'], [5.33, {'sx': 0.7, 'sy': 1.15}, 'out'], [5.34, {'a': 0}, 'hold']]},
         {'id': 'cflame1', 'sprite': 'villa_eject_candlelight.png', 'z': -58, 'x': 4.4, 'y': 0.33, 'pivot': [0.5, 0.03], 's': 0.92, 'wobble': [{'p': 'sx', 'amp': 0.09, 'f': 7.4, 'ph': 1.3}, {'p': 'sy', 'amp': 0.1, 'f': 7.0, 'ph': 2.6}, {'p': 'rot', 'amp': 5, 'f': 3.09, 'ph': 1.3}, {'p': 'rot', 'amp': 20, 'f': 4.2, 't0': 5.1, 't1': 5.6, 'ph': 1.3}], 'keys': [[0, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [5.5, {'a': 1, 'sx': 1, 'sy': 1}, 'hold'], [5.57, {'sx': 1.6, 'sy': 0.4}, 'out'], [5.63, {'sx': 0.7, 'sy': 1.15}, 'out'], [5.64, {'a': 0}, 'hold']]},
     ],
     'player': {'hide': 3.4, 'keys': [[0, {'x': -6.6, 'y': -0.75, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'a': 1, 'flip': 1}, 'lin'], [1.95, {'x': -1.45}, 'out'], [2.15, {'sx': 1, 'sy': 1}, 'hold'], [2.22, {'sx': 0.88, 'sy': 1.15, 'rot': 6}, 'out'], [2.4, {'sx': 1, 'sy': 1, 'rot': 0}, 'io'], [2.5, {'x': -1.45, 'y': -0.75}, 'hold'], [2.62, {'x': -1.3, 'rot': -12, 'sx': 1.08, 'sy': 0.94}, 'out'], [3.0, {'x': -0.15, 'y': 0.45, 'rot': -140, 'sx': 1, 'sy': 1, 'arc': 0.3, 's': 1}, 'out'], [3.32, {'x': 0.5, 'y': -0.98, 'rot': -200, 's': 0.55}, 'in']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 1.95}, {'p': 'x', 'amp': 0.03, 'f': 14, 't0': 2.45, 't1': 2.62}]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -50, 't0': 0, 't1': 7.2, 'rate': 5, 'area': [-0.5, -1.2, 2.1, 1.4], 'vel': [-0.05, -0.08, 0.05, 0.05], 'life': [3, 5], 'size': [0.03, 0.06], 'tint': '#c8d4ea', 'a': 0.55},
         {'sprite': 'villa_eject_puff.png', 'z': 3, 'burst': 3.35, 'n': 5, 'area': [-0.5, -0.25, 1.5, -0.1], 'vel': [-0.5, 0.2, 0.5, 0.6], 'drag': 1.5, 'life': [0.7, 1.1], 'size': [0.3, 0.5], 'grow': 0.6, 'tint': '#b4b0ac', 'a': 0.3},
         {'sprite': 'villa_eject_puff.png', 'z': 5, 'burst': 5.15, 'n': 8, 'area': [-0.8, -0.25, 1.8, -0.05], 'vel': [-0.9, 0.0, 0.9, 0.4], 'drag': 1.6, 'life': [0.7, 1.2], 'size': [0.3, 0.55], 'grow': 0.7, 'tint': '#b4b0ac', 'a': 0.35},
         {'sprite': 'villa_eject_px.png', 'z': 5, 'burst': 3.85, 'n': 8, 'area': [2.6, -1.4, 3.1, 1.1], 'vel': [-0.3, -0.6, 0.3, -0.1], 'acc': [0, -3], 'life': [0.6, 1.0], 'size': [0.03, 0.06], 'tint': '#9a9a90', 'a': 0.8},
         {'sprite': 'villa_eject_puff.png', 'z': -57, 'burst': 5.32, 'n': 3, 'area': [-3.65, 0.4, -3.55, 0.5], 'vel': [-0.2, 0.3, 0.2, 0.7], 'life': [0.9, 1.4], 'size': [0.15, 0.25], 'grow': 0.9, 'tint': '#c4c8d8', 'a': 0.45},
         {'sprite': 'villa_eject_puff.png', 'z': -57, 'burst': 5.62, 'n': 3, 'area': [4.35, 0.4, 4.45, 0.5], 'vel': [-0.2, 0.3, 0.2, 0.7], 'life': [0.9, 1.4], 'size': [0.15, 0.25], 'grow': 0.9, 'tint': '#c4c8d8', 'a': 0.45},
     ],
     'events': [
         {'t': 0.3, 'sound': 'step', 'vol': 0.18},
         {'t': 0.68, 'sound': 'step', 'vol': 0.18},
         {'t': 1.05, 'sound': 'step', 'vol': 0.18},
         {'t': 1.43, 'sound': 'step', 'vol': 0.18},
         {'t': 1.8, 'sound': 'step', 'vol': 0.18},
         {'t': 2.16, 'sound': 'growl', 'vol': 0.5},
         {'t': 2.2, 'sound': 'whoosh', 'vol': 0.5},
         {'t': 2.45, 'sound': 'clack', 'vol': 0.4},
         {'t': 2.7, 'sound': 'whoosh', 'vol': 0.7},
         {'t': 3.32, 'sound': 'thud', 'vol': 0.7},
         {'t': 3.32, 'shake': [0.3, 0.05]},
         {'t': 3.85, 'sound': 'creak', 'vol': 0.5},
         {'t': 4.5, 'sound': 'whoosh', 'vol': 0.3},
         {'t': 4.8, 'sound': 'grind', 'vol': 0.8},
         {'t': 5.15, 'sound': 'thud', 'vol': 0.9},
         {'t': 5.15, 'shake': [0.35, 0.07]},
         {'t': 5.15, 'sound': 'boom', 'vol': 0.35},
         {'t': 5.3, 'sound': 'whoosh', 'vol': 0.3},
         {'t': 5.6, 'sound': 'whoosh', 'vol': 0.3},
         {'t': 6.2, 'sound': 'growl', 'vol': 0.45},
         {'t': 6.25, 'sound': 'organ', 'vol': 0.3},
     ],
    },
    {
     'id': 'skip_ravens',
     'map': 'graveyard',
     'skip': True,
     'title': 'Der Rabenrat',
     'length': 6.6,
     'text': [1.0, 2.8],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.04, 'x': 0.0, 'y': 0.25}, 'lin'], [3.1, {'z': 1.1, 'x': 0.0, 'y': 0.42}, 'io'], [3.3, {'z': 1.08, 'x': 0.05, 'y': 0.42}, 'out'], [5.0, {'z': 1.06, 'x': 0.1, 'y': 0.38}, 'io'], [6.6, {'z': 1.1, 'x': -0.2, 'y': 0.42}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'gy_eject_roost_bg.jpg', 'z': -100},
         {'id': 'moonglow', 'sprite': 'villa_eject_glow.png', 'z': -96, 'x': 0.2, 'y': 1.45, 's': 6.4688, 'tint': '#c8d8f0', 'keys': [[0, {'a': 0.3}, 'io'], [3.15, {'a': 0.3}, 'hold'], [3.2, {'a': 0.7}, 'out'], [3.8, {'a': 0.3}, 'io']], 'flicker': {'amp': 0.15, 'f': 0.25}},
         {'id': 'mist1', 'sprite': 'villa_eject_mist.png', 'z': 20, 'x': -2.8, 'y': -2.3, 's': 3.0, 'a': 0.38, 'tint': '#aab4c8', 'wobble': [{'p': 'x', 'amp': 0.35, 'f': 0.11}]},
         {'id': 'mist2', 'sprite': 'villa_eject_mist.png', 'z': 20, 'x': 3.2, 'y': -2.6, 's': 3.2, 'a': 0.32, 'tint': '#aab4c8', 'wobble': [{'p': 'x', 'amp': 0.3, 'f': 0.1, 'ph': 2}]},
         {'id': 'c0', 'z': -40, 'x': -2.15, 'keys': [[0, {'y': 1.25, 'sy': 1}, 'hold'], [3.14, {'sy': 1}, 'hold'], [3.23, {'sy': 0.8}, 'out'], [0, {'sx': 1}, 'hold'], [0.5, {'sx': -1}, 'hold'], [1.6, {'sx': 1}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 0.6, 'ph': 0}, {'p': 'sy', 'amp': 0.02, 'f': 1.4, 'ph': 0}]},
         {'id': 'c0sitz', 'z': -40, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'c0', 'keys': [[0.0, {'a': 1}, 'hold'], [0.34, {'a': 0}, 'hold'], [0.72, {'a': 1}, 'hold'], [1.44, {'a': 0}, 'hold'], [1.82, {'a': 1}, 'hold'], [3.12, {'a': 0}, 'hold']]},
         {'id': 'c0schau', 'z': -40, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'c0', 'keys': [[0, {'a': 0}, 'hold'], [0.34, {'a': 1}, 'hold'], [0.72, {'a': 0}, 'hold'], [1.44, {'a': 1}, 'hold'], [1.82, {'a': 0}, 'hold']]},
         {'id': 'c0ruf', 'z': -40, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'c0', 'keys': [[0, {'a': 0}, 'hold'], [3.12, {'a': 1}, 'hold'], [3.25, {'a': 0}, 'hold']]},
         {'id': 'f0', 'z': -30, 'keys': [[0, {'x': -2.15, 'y': 1.35, 's': 0.84, 'flip': 1}, 'hold'], [3.38, {'x': -1.221, 'y': 0.906, 'flip': 1, 's': 0.818}, 'lin'], [3.51, {'x': -0.224, 'y': 0.581, 'flip': 1, 's': 0.795}, 'lin'], [3.64, {'x': 0.931, 'y': 0.636, 'flip': 1, 's': 0.773}, 'lin'], [3.77, {'x': 1.814, 'y': 1.049, 'flip': 1, 's': 0.75}, 'lin'], [3.9, {'x': 2.096, 'y': 1.667, 'flip': 1, 's': 0.728}, 'lin'], [4.03, {'x': 1.672, 'y': 2.261, 'flip': -1, 's': 0.706}, 'lin'], [4.16, {'x': 0.7, 'y': 2.608, 'flip': -1, 's': 0.683}, 'lin'], [4.29, {'x': -0.458, 'y': 2.58, 'flip': -1, 's': 0.661}, 'lin'], [4.99, {'x': -7.2, 'y': 3.0, 's': 0.448, 'flip': -1}, 'in']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 1.6, 'ph': 0}]},
         {'id': 'w0_0', 'z': -30, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f0', 'keys': [[0, {'a': 0}, 'hold'], [3.25, {'a': 1}, 'hold'], [3.308, {'a': 0}, 'hold'], [3.483, {'a': 1}, 'hold'], [3.541, {'a': 0}, 'hold'], [3.715, {'a': 1}, 'hold'], [3.773, {'a': 0}, 'hold'], [3.948, {'a': 1}, 'hold'], [4.006, {'a': 0}, 'hold'], [4.18, {'a': 1}, 'hold'], [4.238, {'a': 0}, 'hold'], [4.413, {'a': 1}, 'hold'], [4.471, {'a': 0}, 'hold'], [4.645, {'a': 1}, 'hold'], [4.703, {'a': 0}, 'hold'], [4.878, {'a': 1}, 'hold'], [4.936, {'a': 0}, 'hold']]},
         {'id': 'w0_1', 'z': -30, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f0', 'keys': [[0, {'a': 0}, 'hold'], [3.308, {'a': 1}, 'hold'], [3.366, {'a': 0}, 'hold'], [3.424, {'a': 1}, 'hold'], [3.483, {'a': 0}, 'hold'], [3.541, {'a': 1}, 'hold'], [3.599, {'a': 0}, 'hold'], [3.657, {'a': 1}, 'hold'], [3.715, {'a': 0}, 'hold'], [3.773, {'a': 1}, 'hold'], [3.831, {'a': 0}, 'hold'], [3.89, {'a': 1}, 'hold'], [3.948, {'a': 0}, 'hold'], [4.006, {'a': 1}, 'hold'], [4.064, {'a': 0}, 'hold'], [4.122, {'a': 1}, 'hold'], [4.18, {'a': 0}, 'hold'], [4.238, {'a': 1}, 'hold'], [4.297, {'a': 0}, 'hold'], [4.355, {'a': 1}, 'hold'], [4.413, {'a': 0}, 'hold'], [4.471, {'a': 1}, 'hold'], [4.529, {'a': 0}, 'hold'], [4.587, {'a': 1}, 'hold'], [4.645, {'a': 0}, 'hold'], [4.703, {'a': 1}, 'hold'], [4.762, {'a': 0}, 'hold'], [4.82, {'a': 1}, 'hold'], [4.878, {'a': 0}, 'hold'], [4.936, {'a': 1}, 'hold'], [4.99, {'a': 0}, 'hold']]},
         {'id': 'w0_2', 'z': -30, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f0', 'keys': [[0, {'a': 0}, 'hold'], [3.366, {'a': 1}, 'hold'], [3.424, {'a': 0}, 'hold'], [3.599, {'a': 1}, 'hold'], [3.657, {'a': 0}, 'hold'], [3.831, {'a': 1}, 'hold'], [3.89, {'a': 0}, 'hold'], [4.064, {'a': 1}, 'hold'], [4.122, {'a': 0}, 'hold'], [4.297, {'a': 1}, 'hold'], [4.355, {'a': 0}, 'hold'], [4.529, {'a': 1}, 'hold'], [4.587, {'a': 0}, 'hold'], [4.762, {'a': 1}, 'hold'], [4.82, {'a': 0}, 'hold']]},
         {'id': 'c1', 'z': -39, 'x': -1.35, 'keys': [[0, {'y': 1.62, 'sy': 1}, 'hold'], [3.187, {'sy': 1}, 'hold'], [3.277, {'sy': 0.8}, 'out'], [0, {'sx': -1}, 'hold'], [0.87, {'sx': 1}, 'hold'], [1.97, {'sx': -1}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 0.73, 'ph': 1}, {'p': 'sy', 'amp': 0.02, 'f': 1.5, 'ph': 1}]},
         {'id': 'c1sitz', 'z': -39, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'c1', 'keys': [[0.0, {'a': 1}, 'hold'], [0.71, {'a': 0}, 'hold'], [1.09, {'a': 1}, 'hold'], [1.3, {'a': 0}, 'hold'], [1.52, {'a': 1}, 'hold'], [1.81, {'a': 0}, 'hold'], [2.19, {'a': 1}, 'hold'], [3.14, {'a': 0}, 'hold']]},
         {'id': 'c1schau', 'z': -39, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'c1', 'keys': [[0, {'a': 0}, 'hold'], [0.71, {'a': 1}, 'hold'], [1.09, {'a': 0}, 'hold'], [1.81, {'a': 1}, 'hold'], [2.19, {'a': 0}, 'hold']]},
         {'id': 'c1ruf', 'z': -39, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'c1', 'keys': [[0, {'a': 0}, 'hold'], [1.3, {'a': 1}, 'hold'], [1.52, {'a': 0}, 'hold'], [3.14, {'a': 1}, 'hold'], [3.297, {'a': 0}, 'hold']]},
         {'id': 'f1', 'z': -29, 'keys': [[0, {'x': -1.35, 'y': 1.72, 's': 0.84, 'flip': -1}, 'hold'], [3.427, {'x': -1.425, 'y': 2.349, 'flip': -1, 's': 0.818}, 'lin'], [3.557, {'x': -0.332, 'y': 2.729, 'flip': 1, 's': 0.795}, 'lin'], [3.687, {'x': 0.96, 'y': 2.689, 'flip': 1, 's': 0.773}, 'lin'], [3.817, {'x': 1.968, 'y': 2.243, 'flip': 1, 's': 0.75}, 'lin'], [3.947, {'x': 2.319, 'y': 1.558, 'flip': 1, 's': 0.728}, 'lin'], [4.077, {'x': 1.88, 'y': 0.889, 'flip': -1, 's': 0.706}, 'lin'], [4.207, {'x': 0.817, 'y': 0.484, 'flip': -1, 's': 0.683}, 'lin'], [4.337, {'x': -0.477, 'y': 0.495, 'flip': -1, 's': 0.661}, 'lin'], [5.037, {'x': -7.2, 'y': 3.2, 's': 0.448, 'flip': -1}, 'in']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 1.7, 'ph': 1}]},
         {'id': 'w1_0', 'z': -29, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f1', 'keys': [[0, {'a': 0}, 'hold'], [3.297, {'a': 1}, 'hold'], [3.352, {'a': 0}, 'hold'], [3.518, {'a': 1}, 'hold'], [3.574, {'a': 0}, 'hold'], [3.739, {'a': 1}, 'hold'], [3.795, {'a': 0}, 'hold'], [3.961, {'a': 1}, 'hold'], [4.016, {'a': 0}, 'hold'], [4.182, {'a': 1}, 'hold'], [4.237, {'a': 0}, 'hold'], [4.403, {'a': 1}, 'hold'], [4.459, {'a': 0}, 'hold'], [4.624, {'a': 1}, 'hold'], [4.68, {'a': 0}, 'hold'], [4.846, {'a': 1}, 'hold'], [4.901, {'a': 0}, 'hold']]},
         {'id': 'w1_1', 'z': -29, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f1', 'keys': [[0, {'a': 0}, 'hold'], [3.352, {'a': 1}, 'hold'], [3.408, {'a': 0}, 'hold'], [3.463, {'a': 1}, 'hold'], [3.518, {'a': 0}, 'hold'], [3.574, {'a': 1}, 'hold'], [3.629, {'a': 0}, 'hold'], [3.684, {'a': 1}, 'hold'], [3.739, {'a': 0}, 'hold'], [3.795, {'a': 1}, 'hold'], [3.85, {'a': 0}, 'hold'], [3.905, {'a': 1}, 'hold'], [3.961, {'a': 0}, 'hold'], [4.016, {'a': 1}, 'hold'], [4.071, {'a': 0}, 'hold'], [4.127, {'a': 1}, 'hold'], [4.182, {'a': 0}, 'hold'], [4.237, {'a': 1}, 'hold'], [4.293, {'a': 0}, 'hold'], [4.348, {'a': 1}, 'hold'], [4.403, {'a': 0}, 'hold'], [4.459, {'a': 1}, 'hold'], [4.514, {'a': 0}, 'hold'], [4.569, {'a': 1}, 'hold'], [4.624, {'a': 0}, 'hold'], [4.68, {'a': 1}, 'hold'], [4.735, {'a': 0}, 'hold'], [4.79, {'a': 1}, 'hold'], [4.846, {'a': 0}, 'hold'], [4.901, {'a': 1}, 'hold'], [4.956, {'a': 0}, 'hold'], [5.012, {'a': 1}, 'hold'], [5.037, {'a': 0}, 'hold']]},
         {'id': 'w1_2', 'z': -29, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f1', 'keys': [[0, {'a': 0}, 'hold'], [3.408, {'a': 1}, 'hold'], [3.463, {'a': 0}, 'hold'], [3.629, {'a': 1}, 'hold'], [3.684, {'a': 0}, 'hold'], [3.85, {'a': 1}, 'hold'], [3.905, {'a': 0}, 'hold'], [4.071, {'a': 1}, 'hold'], [4.127, {'a': 0}, 'hold'], [4.293, {'a': 1}, 'hold'], [4.348, {'a': 0}, 'hold'], [4.514, {'a': 1}, 'hold'], [4.569, {'a': 0}, 'hold'], [4.735, {'a': 1}, 'hold'], [4.79, {'a': 0}, 'hold'], [4.956, {'a': 1}, 'hold'], [5.012, {'a': 0}, 'hold']]},
         {'id': 'c2', 'z': -38, 'x': -0.55, 'keys': [[0, {'y': 1.92, 'sy': 1}, 'hold'], [3.234, {'sy': 1}, 'hold'], [3.324, {'sy': 0.8}, 'out'], [0, {'sx': 1}, 'hold'], [1.24, {'sx': -1}, 'hold'], [2.34, {'sx': 1}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 0.86, 'ph': 2}, {'p': 'sy', 'amp': 0.02, 'f': 1.6, 'ph': 2}]},
         {'id': 'c2sitz', 'z': -38, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'c2', 'keys': [[0.0, {'a': 1}, 'hold'], [1.08, {'a': 0}, 'hold'], [1.46, {'a': 1}, 'hold'], [2.18, {'a': 0}, 'hold'], [2.56, {'a': 1}, 'hold'], [3.16, {'a': 0}, 'hold']]},
         {'id': 'c2schau', 'z': -38, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'c2', 'keys': [[0, {'a': 0}, 'hold'], [1.08, {'a': 1}, 'hold'], [1.46, {'a': 0}, 'hold'], [2.18, {'a': 1}, 'hold'], [2.56, {'a': 0}, 'hold']]},
         {'id': 'c2ruf', 'z': -38, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'c2', 'keys': [[0, {'a': 0}, 'hold'], [3.16, {'a': 1}, 'hold'], [3.344, {'a': 0}, 'hold']]},
         {'id': 'f2', 'z': -28, 'keys': [[0, {'x': -0.55, 'y': 2.02, 's': 0.84, 'flip': 1}, 'hold'], [3.474, {'x': -2.126, 'y': 1.459, 'flip': -1, 's': 0.818}, 'lin'], [3.604, {'x': -1.544, 'y': 0.742, 'flip': 1, 's': 0.795}, 'lin'], [3.734, {'x': -0.314, 'y': 0.344, 'flip': 1, 's': 0.773}, 'lin'], [3.864, {'x': 1.108, 'y': 0.414, 'flip': 1, 's': 0.75}, 'lin'], [3.994, {'x': 2.192, 'y': 0.925, 'flip': 1, 's': 0.728}, 'lin'], [4.124, {'x': 2.535, 'y': 1.687, 'flip': 1, 's': 0.706}, 'lin'], [4.254, {'x': 2.008, 'y': 2.417, 'flip': -1, 's': 0.683}, 'lin'], [4.384, {'x': 0.808, 'y': 2.843, 'flip': -1, 's': 0.661}, 'lin'], [5.084, {'x': 7.2, 'y': 3.4, 's': 0.448, 'flip': 1}, 'in']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 1.8, 'ph': 2}]},
         {'id': 'w2_0', 'z': -28, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f2', 'keys': [[0, {'a': 0}, 'hold'], [3.344, {'a': 1}, 'hold'], [3.397, {'a': 0}, 'hold'], [3.555, {'a': 1}, 'hold'], [3.608, {'a': 0}, 'hold'], [3.766, {'a': 1}, 'hold'], [3.819, {'a': 0}, 'hold'], [3.977, {'a': 1}, 'hold'], [4.03, {'a': 0}, 'hold'], [4.188, {'a': 1}, 'hold'], [4.241, {'a': 0}, 'hold'], [4.399, {'a': 1}, 'hold'], [4.452, {'a': 0}, 'hold'], [4.61, {'a': 1}, 'hold'], [4.663, {'a': 0}, 'hold'], [4.821, {'a': 1}, 'hold'], [4.874, {'a': 0}, 'hold'], [5.032, {'a': 1}, 'hold'], [5.084, {'a': 0}, 'hold']]},
         {'id': 'w2_1', 'z': -28, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f2', 'keys': [[0, {'a': 0}, 'hold'], [3.397, {'a': 1}, 'hold'], [3.449, {'a': 0}, 'hold'], [3.502, {'a': 1}, 'hold'], [3.555, {'a': 0}, 'hold'], [3.608, {'a': 1}, 'hold'], [3.66, {'a': 0}, 'hold'], [3.713, {'a': 1}, 'hold'], [3.766, {'a': 0}, 'hold'], [3.819, {'a': 1}, 'hold'], [3.871, {'a': 0}, 'hold'], [3.924, {'a': 1}, 'hold'], [3.977, {'a': 0}, 'hold'], [4.03, {'a': 1}, 'hold'], [4.082, {'a': 0}, 'hold'], [4.135, {'a': 1}, 'hold'], [4.188, {'a': 0}, 'hold'], [4.241, {'a': 1}, 'hold'], [4.293, {'a': 0}, 'hold'], [4.346, {'a': 1}, 'hold'], [4.399, {'a': 0}, 'hold'], [4.452, {'a': 1}, 'hold'], [4.504, {'a': 0}, 'hold'], [4.557, {'a': 1}, 'hold'], [4.61, {'a': 0}, 'hold'], [4.663, {'a': 1}, 'hold'], [4.715, {'a': 0}, 'hold'], [4.768, {'a': 1}, 'hold'], [4.821, {'a': 0}, 'hold'], [4.874, {'a': 1}, 'hold'], [4.926, {'a': 0}, 'hold'], [4.979, {'a': 1}, 'hold'], [5.032, {'a': 0}, 'hold']]},
         {'id': 'w2_2', 'z': -28, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f2', 'keys': [[0, {'a': 0}, 'hold'], [3.449, {'a': 1}, 'hold'], [3.502, {'a': 0}, 'hold'], [3.66, {'a': 1}, 'hold'], [3.713, {'a': 0}, 'hold'], [3.871, {'a': 1}, 'hold'], [3.924, {'a': 0}, 'hold'], [4.082, {'a': 1}, 'hold'], [4.135, {'a': 0}, 'hold'], [4.293, {'a': 1}, 'hold'], [4.346, {'a': 0}, 'hold'], [4.504, {'a': 1}, 'hold'], [4.557, {'a': 0}, 'hold'], [4.715, {'a': 1}, 'hold'], [4.768, {'a': 0}, 'hold'], [4.926, {'a': 1}, 'hold'], [4.979, {'a': 0}, 'hold']]},
         {'id': 'c3', 'z': -37, 'x': 0.85, 'keys': [[0, {'y': 1.78, 'sy': 1}, 'hold'], [3.281, {'sy': 1}, 'hold'], [3.371, {'sy': 0.8}, 'out'], [0, {'sx': -1}, 'hold'], [1.61, {'sx': 1}, 'hold'], [2.71, {'sx': -1}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 0.99, 'ph': 3}, {'p': 'sy', 'amp': 0.02, 'f': 1.7, 'ph': 3}]},
         {'id': 'c3sitz', 'z': -37, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'c3', 'keys': [[0.0, {'a': 1}, 'hold'], [1.45, {'a': 0}, 'hold'], [1.83, {'a': 1}, 'hold'], [2.55, {'a': 0}, 'hold'], [2.93, {'a': 1}, 'hold'], [3.12, {'a': 0}, 'hold']]},
         {'id': 'c3schau', 'z': -37, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'c3', 'keys': [[0, {'a': 0}, 'hold'], [1.45, {'a': 1}, 'hold'], [1.83, {'a': 0}, 'hold'], [2.55, {'a': 1}, 'hold'], [2.93, {'a': 0}, 'hold']]},
         {'id': 'c3ruf', 'z': -37, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'c3', 'keys': [[0, {'a': 0}, 'hold'], [3.12, {'a': 1}, 'hold'], [3.391, {'a': 0}, 'hold']]},
         {'id': 'f3', 'z': -27, 'keys': [[0, {'x': 0.85, 'y': 1.88, 's': 0.84, 'flip': -1}, 'hold'], [3.521, {'x': 2.702, 'y': 1.302, 'flip': 1, 's': 0.818}, 'lin'], [3.651, {'x': 1.922, 'y': 0.558, 'flip': -1, 's': 0.795}, 'lin'], [3.781, {'x': 0.5, 'y': 0.202, 'flip': -1, 's': 0.773}, 'lin'], [3.911, {'x': -1.033, 'y': 0.366, 'flip': -1, 's': 0.75}, 'lin'], [4.041, {'x': -2.107, 'y': 0.99, 'flip': -1, 's': 0.728}, 'lin'], [4.171, {'x': -2.322, 'y': 1.841, 'flip': -1, 's': 0.706}, 'lin'], [4.301, {'x': -1.599, 'y': 2.602, 'flip': 1, 's': 0.683}, 'lin'], [4.431, {'x': -0.206, 'y': 2.99, 'flip': 1, 's': 0.661}, 'lin'], [5.131, {'x': -7.2, 'y': 3.0, 's': 0.448, 'flip': -1}, 'in']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 1.9, 'ph': 3}]},
         {'id': 'w3_0', 'z': -27, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f3', 'keys': [[0, {'a': 0}, 'hold'], [3.391, {'a': 1}, 'hold'], [3.441, {'a': 0}, 'hold'], [3.593, {'a': 1}, 'hold'], [3.643, {'a': 0}, 'hold'], [3.794, {'a': 1}, 'hold'], [3.845, {'a': 0}, 'hold'], [3.996, {'a': 1}, 'hold'], [4.046, {'a': 0}, 'hold'], [4.197, {'a': 1}, 'hold'], [4.248, {'a': 0}, 'hold'], [4.399, {'a': 1}, 'hold'], [4.449, {'a': 0}, 'hold'], [4.601, {'a': 1}, 'hold'], [4.651, {'a': 0}, 'hold'], [4.802, {'a': 1}, 'hold'], [4.853, {'a': 0}, 'hold'], [5.004, {'a': 1}, 'hold'], [5.054, {'a': 0}, 'hold']]},
         {'id': 'w3_1', 'z': -27, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f3', 'keys': [[0, {'a': 0}, 'hold'], [3.441, {'a': 1}, 'hold'], [3.492, {'a': 0}, 'hold'], [3.542, {'a': 1}, 'hold'], [3.593, {'a': 0}, 'hold'], [3.643, {'a': 1}, 'hold'], [3.693, {'a': 0}, 'hold'], [3.744, {'a': 1}, 'hold'], [3.794, {'a': 0}, 'hold'], [3.845, {'a': 1}, 'hold'], [3.895, {'a': 0}, 'hold'], [3.945, {'a': 1}, 'hold'], [3.996, {'a': 0}, 'hold'], [4.046, {'a': 1}, 'hold'], [4.097, {'a': 0}, 'hold'], [4.147, {'a': 1}, 'hold'], [4.197, {'a': 0}, 'hold'], [4.248, {'a': 1}, 'hold'], [4.298, {'a': 0}, 'hold'], [4.349, {'a': 1}, 'hold'], [4.399, {'a': 0}, 'hold'], [4.449, {'a': 1}, 'hold'], [4.5, {'a': 0}, 'hold'], [4.55, {'a': 1}, 'hold'], [4.601, {'a': 0}, 'hold'], [4.651, {'a': 1}, 'hold'], [4.701, {'a': 0}, 'hold'], [4.752, {'a': 1}, 'hold'], [4.802, {'a': 0}, 'hold'], [4.853, {'a': 1}, 'hold'], [4.903, {'a': 0}, 'hold'], [4.954, {'a': 1}, 'hold'], [5.004, {'a': 0}, 'hold'], [5.054, {'a': 1}, 'hold'], [5.105, {'a': 0}, 'hold']]},
         {'id': 'w3_2', 'z': -27, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f3', 'keys': [[0, {'a': 0}, 'hold'], [3.492, {'a': 1}, 'hold'], [3.542, {'a': 0}, 'hold'], [3.693, {'a': 1}, 'hold'], [3.744, {'a': 0}, 'hold'], [3.895, {'a': 1}, 'hold'], [3.945, {'a': 0}, 'hold'], [4.097, {'a': 1}, 'hold'], [4.147, {'a': 0}, 'hold'], [4.298, {'a': 1}, 'hold'], [4.349, {'a': 0}, 'hold'], [4.5, {'a': 1}, 'hold'], [4.55, {'a': 0}, 'hold'], [4.701, {'a': 1}, 'hold'], [4.752, {'a': 0}, 'hold'], [4.903, {'a': 1}, 'hold'], [4.954, {'a': 0}, 'hold'], [5.105, {'a': 1}, 'hold'], [5.131, {'a': 0}, 'hold']]},
         {'id': 'c4', 'z': -36, 'x': 1.7, 'keys': [[0, {'y': 1.45, 'sy': 1}, 'hold'], [3.328, {'sy': 1}, 'hold'], [3.418, {'sy': 0.8}, 'out'], [0, {'sx': 1}, 'hold'], [1.98, {'sx': -1}, 'hold'], [0.68, {'sx': 1}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 1.12, 'ph': 4}, {'p': 'sy', 'amp': 0.02, 'f': 1.8, 'ph': 4}]},
         {'id': 'c4sitz', 'z': -36, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'c4', 'keys': [[0.0, {'a': 1}, 'hold'], [0.52, {'a': 0}, 'hold'], [0.9, {'a': 1}, 'hold'], [1.82, {'a': 0}, 'hold'], [2.2, {'a': 1}, 'hold'], [3.14, {'a': 0}, 'hold']]},
         {'id': 'c4schau', 'z': -36, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'c4', 'keys': [[0, {'a': 0}, 'hold'], [0.52, {'a': 1}, 'hold'], [0.9, {'a': 0}, 'hold'], [1.82, {'a': 1}, 'hold'], [2.2, {'a': 0}, 'hold']]},
         {'id': 'c4ruf', 'z': -36, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'c4', 'keys': [[0, {'a': 0}, 'hold'], [3.14, {'a': 1}, 'hold'], [3.438, {'a': 0}, 'hold']]},
         {'id': 'f4', 'z': -26, 'keys': [[0, {'x': 1.7, 'y': 1.55, 's': 0.84, 'flip': 1}, 'hold'], [3.568, {'x': 1.782, 'y': 2.179, 'flip': 1, 's': 0.818}, 'lin'], [3.698, {'x': 0.877, 'y': 2.576, 'flip': -1, 's': 0.795}, 'lin'], [3.828, {'x': -0.281, 'y': 2.611, 'flip': -1, 's': 0.773}, 'lin'], [3.958, {'x': -1.259, 'y': 2.269, 'flip': -1, 's': 0.75}, 'lin'], [4.088, {'x': -1.695, 'y': 1.678, 'flip': -1, 's': 0.728}, 'lin'], [4.218, {'x': -1.425, 'y': 1.058, 'flip': 1, 's': 0.706}, 'lin'], [4.348, {'x': -0.55, 'y': 0.64, 'flip': 1, 's': 0.683}, 'lin'], [4.478, {'x': 0.604, 'y': 0.579, 'flip': 1, 's': 0.661}, 'lin'], [5.178, {'x': 7.2, 'y': 3.2, 's': 0.448, 'flip': 1}, 'in']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 2.0, 'ph': 4}]},
         {'id': 'w4_0', 'z': -26, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f4', 'keys': [[0, {'a': 0}, 'hold'], [3.438, {'a': 1}, 'hold'], [3.486, {'a': 0}, 'hold'], [3.631, {'a': 1}, 'hold'], [3.679, {'a': 0}, 'hold'], [3.824, {'a': 1}, 'hold'], [3.872, {'a': 0}, 'hold'], [4.017, {'a': 1}, 'hold'], [4.065, {'a': 0}, 'hold'], [4.21, {'a': 1}, 'hold'], [4.258, {'a': 0}, 'hold'], [4.403, {'a': 1}, 'hold'], [4.452, {'a': 0}, 'hold'], [4.596, {'a': 1}, 'hold'], [4.645, {'a': 0}, 'hold'], [4.789, {'a': 1}, 'hold'], [4.838, {'a': 0}, 'hold'], [4.982, {'a': 1}, 'hold'], [5.031, {'a': 0}, 'hold']]},
         {'id': 'w4_1', 'z': -26, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f4', 'keys': [[0, {'a': 0}, 'hold'], [3.486, {'a': 1}, 'hold'], [3.535, {'a': 0}, 'hold'], [3.583, {'a': 1}, 'hold'], [3.631, {'a': 0}, 'hold'], [3.679, {'a': 1}, 'hold'], [3.728, {'a': 0}, 'hold'], [3.776, {'a': 1}, 'hold'], [3.824, {'a': 0}, 'hold'], [3.872, {'a': 1}, 'hold'], [3.921, {'a': 0}, 'hold'], [3.969, {'a': 1}, 'hold'], [4.017, {'a': 0}, 'hold'], [4.065, {'a': 1}, 'hold'], [4.114, {'a': 0}, 'hold'], [4.162, {'a': 1}, 'hold'], [4.21, {'a': 0}, 'hold'], [4.258, {'a': 1}, 'hold'], [4.307, {'a': 0}, 'hold'], [4.355, {'a': 1}, 'hold'], [4.403, {'a': 0}, 'hold'], [4.452, {'a': 1}, 'hold'], [4.5, {'a': 0}, 'hold'], [4.548, {'a': 1}, 'hold'], [4.596, {'a': 0}, 'hold'], [4.645, {'a': 1}, 'hold'], [4.693, {'a': 0}, 'hold'], [4.741, {'a': 1}, 'hold'], [4.789, {'a': 0}, 'hold'], [4.838, {'a': 1}, 'hold'], [4.886, {'a': 0}, 'hold'], [4.934, {'a': 1}, 'hold'], [4.982, {'a': 0}, 'hold'], [5.031, {'a': 1}, 'hold'], [5.079, {'a': 0}, 'hold'], [5.127, {'a': 1}, 'hold'], [5.175, {'a': 0}, 'hold']]},
         {'id': 'w4_2', 'z': -26, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f4', 'keys': [[0, {'a': 0}, 'hold'], [3.535, {'a': 1}, 'hold'], [3.583, {'a': 0}, 'hold'], [3.728, {'a': 1}, 'hold'], [3.776, {'a': 0}, 'hold'], [3.921, {'a': 1}, 'hold'], [3.969, {'a': 0}, 'hold'], [4.114, {'a': 1}, 'hold'], [4.162, {'a': 0}, 'hold'], [4.307, {'a': 1}, 'hold'], [4.355, {'a': 0}, 'hold'], [4.5, {'a': 1}, 'hold'], [4.548, {'a': 0}, 'hold'], [4.693, {'a': 1}, 'hold'], [4.741, {'a': 0}, 'hold'], [4.886, {'a': 1}, 'hold'], [4.934, {'a': 0}, 'hold'], [5.079, {'a': 1}, 'hold'], [5.127, {'a': 0}, 'hold']]},
         {'id': 'c5', 'z': -35, 'x': 2.55, 'keys': [[0, {'y': 0.85, 'sy': 1}, 'hold'], [3.375, {'sy': 1}, 'hold'], [3.465, {'sy': 0.8}, 'out'], [0, {'sx': -1}, 'hold'], [2.35, {'sx': 1}, 'hold'], [1.05, {'sx': -1}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 1.25, 'ph': 5}, {'p': 'sy', 'amp': 0.02, 'f': 1.9, 'ph': 5}]},
         {'id': 'c5sitz', 'z': -35, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'c5', 'keys': [[0.0, {'a': 1}, 'hold'], [0.89, {'a': 0}, 'hold'], [1.27, {'a': 1}, 'hold'], [2.19, {'a': 0}, 'hold'], [2.57, {'a': 1}, 'hold'], [2.62, {'a': 0}, 'hold'], [2.86, {'a': 1}, 'hold'], [3.16, {'a': 0}, 'hold']]},
         {'id': 'c5schau', 'z': -35, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'c5', 'keys': [[0, {'a': 0}, 'hold'], [0.89, {'a': 1}, 'hold'], [1.27, {'a': 0}, 'hold'], [2.19, {'a': 1}, 'hold'], [2.57, {'a': 0}, 'hold']]},
         {'id': 'c5ruf', 'z': -35, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'c5', 'keys': [[0, {'a': 0}, 'hold'], [2.62, {'a': 1}, 'hold'], [2.86, {'a': 0}, 'hold'], [3.16, {'a': 1}, 'hold'], [3.485, {'a': 0}, 'hold']]},
         {'id': 'f5', 'z': -25, 'keys': [[0, {'x': 2.55, 'y': 0.95, 's': 0.84, 'flip': -1}, 'hold'], [3.615, {'x': 1.535, 'y': 0.694, 'flip': -1, 's': 0.818}, 'lin'], [3.745, {'x': 0.329, 'y': 0.436, 'flip': -1, 's': 0.795}, 'lin'], [3.875, {'x': -0.924, 'y': 0.612, 'flip': -1, 's': 0.773}, 'lin'], [4.005, {'x': -1.759, 'y': 1.155, 'flip': -1, 's': 0.75}, 'lin'], [4.135, {'x': -1.865, 'y': 1.864, 'flip': -1, 's': 0.728}, 'lin'], [4.265, {'x': -1.202, 'y': 2.475, 'flip': 1, 's': 0.706}, 'lin'], [4.395, {'x': -0.017, 'y': 2.76, 'flip': 1, 's': 0.683}, 'lin'], [4.525, {'x': 1.249, 'y': 2.613, 'flip': 1, 's': 0.661}, 'lin'], [5.225, {'x': 7.2, 'y': 3.4, 's': 0.448, 'flip': 1}, 'in']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 2.1, 'ph': 5}]},
         {'id': 'w5_0', 'z': -25, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f5', 'keys': [[0, {'a': 0}, 'hold'], [3.485, {'a': 1}, 'hold'], [3.531, {'a': 0}, 'hold'], [3.67, {'a': 1}, 'hold'], [3.716, {'a': 0}, 'hold'], [3.855, {'a': 1}, 'hold'], [3.902, {'a': 0}, 'hold'], [4.041, {'a': 1}, 'hold'], [4.087, {'a': 0}, 'hold'], [4.226, {'a': 1}, 'hold'], [4.272, {'a': 0}, 'hold'], [4.411, {'a': 1}, 'hold'], [4.457, {'a': 0}, 'hold'], [4.596, {'a': 1}, 'hold'], [4.642, {'a': 0}, 'hold'], [4.781, {'a': 1}, 'hold'], [4.828, {'a': 0}, 'hold'], [4.966, {'a': 1}, 'hold'], [5.013, {'a': 0}, 'hold'], [5.152, {'a': 1}, 'hold'], [5.198, {'a': 0}, 'hold']]},
         {'id': 'w5_1', 'z': -25, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f5', 'keys': [[0, {'a': 0}, 'hold'], [3.531, {'a': 1}, 'hold'], [3.578, {'a': 0}, 'hold'], [3.624, {'a': 1}, 'hold'], [3.67, {'a': 0}, 'hold'], [3.716, {'a': 1}, 'hold'], [3.763, {'a': 0}, 'hold'], [3.809, {'a': 1}, 'hold'], [3.855, {'a': 0}, 'hold'], [3.902, {'a': 1}, 'hold'], [3.948, {'a': 0}, 'hold'], [3.994, {'a': 1}, 'hold'], [4.041, {'a': 0}, 'hold'], [4.087, {'a': 1}, 'hold'], [4.133, {'a': 0}, 'hold'], [4.179, {'a': 1}, 'hold'], [4.226, {'a': 0}, 'hold'], [4.272, {'a': 1}, 'hold'], [4.318, {'a': 0}, 'hold'], [4.365, {'a': 1}, 'hold'], [4.411, {'a': 0}, 'hold'], [4.457, {'a': 1}, 'hold'], [4.504, {'a': 0}, 'hold'], [4.55, {'a': 1}, 'hold'], [4.596, {'a': 0}, 'hold'], [4.642, {'a': 1}, 'hold'], [4.689, {'a': 0}, 'hold'], [4.735, {'a': 1}, 'hold'], [4.781, {'a': 0}, 'hold'], [4.828, {'a': 1}, 'hold'], [4.874, {'a': 0}, 'hold'], [4.92, {'a': 1}, 'hold'], [4.966, {'a': 0}, 'hold'], [5.013, {'a': 1}, 'hold'], [5.059, {'a': 0}, 'hold'], [5.105, {'a': 1}, 'hold'], [5.152, {'a': 0}, 'hold'], [5.198, {'a': 1}, 'hold'], [5.225, {'a': 0}, 'hold']]},
         {'id': 'w5_2', 'z': -25, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f5', 'keys': [[0, {'a': 0}, 'hold'], [3.578, {'a': 1}, 'hold'], [3.624, {'a': 0}, 'hold'], [3.763, {'a': 1}, 'hold'], [3.809, {'a': 0}, 'hold'], [3.948, {'a': 1}, 'hold'], [3.994, {'a': 0}, 'hold'], [4.133, {'a': 1}, 'hold'], [4.179, {'a': 0}, 'hold'], [4.318, {'a': 1}, 'hold'], [4.365, {'a': 0}, 'hold'], [4.504, {'a': 1}, 'hold'], [4.55, {'a': 0}, 'hold'], [4.689, {'a': 1}, 'hold'], [4.735, {'a': 0}, 'hold'], [4.874, {'a': 1}, 'hold'], [4.92, {'a': 0}, 'hold'], [5.059, {'a': 1}, 'hold'], [5.105, {'a': 0}, 'hold']]},
         {'id': 'c6', 'z': -34, 'x': -2.9, 'keys': [[0, {'y': 0.4, 'sy': 1}, 'hold'], [3.172, {'sy': 1}, 'hold'], [3.262, {'sy': 0.8}, 'out'], [0, {'sx': 1}, 'hold'], [2.72, {'sx': -1}, 'hold'], [1.42, {'sx': 1}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 1.38, 'ph': 6}, {'p': 'sy', 'amp': 0.02, 'f': 2.0, 'ph': 6}]},
         {'id': 'c6sitz', 'z': -34, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'c6', 'keys': [[0.0, {'a': 1}, 'hold'], [1.26, {'a': 0}, 'hold'], [1.64, {'a': 1}, 'hold'], [2.56, {'a': 0}, 'hold'], [2.94, {'a': 1}, 'hold'], [3.12, {'a': 0}, 'hold']]},
         {'id': 'c6schau', 'z': -34, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'c6', 'keys': [[0, {'a': 0}, 'hold'], [1.26, {'a': 1}, 'hold'], [1.64, {'a': 0}, 'hold'], [2.56, {'a': 1}, 'hold'], [2.94, {'a': 0}, 'hold']]},
         {'id': 'c6ruf', 'z': -34, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'c6', 'keys': [[0, {'a': 0}, 'hold'], [3.12, {'a': 1}, 'hold'], [3.282, {'a': 0}, 'hold']]},
         {'id': 'f6', 'z': -24, 'keys': [[0, {'x': -2.9, 'y': 0.5, 's': 0.84, 'flip': 1}, 'hold'], [3.412, {'x': -1.14, 'y': 0.545, 'flip': 1, 's': 0.818}, 'lin'], [3.542, {'x': 0.224, 'y': 0.313, 'flip': 1, 's': 0.795}, 'lin'], [3.672, {'x': 1.579, 'y': 0.56, 'flip': 1, 's': 0.773}, 'lin'], [3.802, {'x': 2.421, 'y': 1.194, 'flip': 1, 's': 0.75}, 'lin'], [3.932, {'x': 2.436, 'y': 1.98, 'flip': 1, 's': 0.728}, 'lin'], [4.062, {'x': 1.619, 'y': 2.623, 'flip': -1, 's': 0.706}, 'lin'], [4.192, {'x': 0.273, 'y': 2.886, 'flip': -1, 's': 0.683}, 'lin'], [4.322, {'x': -1.099, 'y': 2.67, 'flip': -1, 's': 0.661}, 'lin'], [5.022, {'x': -7.2, 'y': 3.0, 's': 0.448, 'flip': -1}, 'in']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 2.2, 'ph': 6}]},
         {'id': 'w6_0', 'z': -24, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f6', 'keys': [[0, {'a': 0}, 'hold'], [3.282, {'a': 1}, 'hold'], [3.326, {'a': 0}, 'hold'], [3.46, {'a': 1}, 'hold'], [3.504, {'a': 0}, 'hold'], [3.638, {'a': 1}, 'hold'], [3.682, {'a': 0}, 'hold'], [3.816, {'a': 1}, 'hold'], [3.86, {'a': 0}, 'hold'], [3.994, {'a': 1}, 'hold'], [4.038, {'a': 0}, 'hold'], [4.172, {'a': 1}, 'hold'], [4.216, {'a': 0}, 'hold'], [4.35, {'a': 1}, 'hold'], [4.394, {'a': 0}, 'hold'], [4.528, {'a': 1}, 'hold'], [4.572, {'a': 0}, 'hold'], [4.705, {'a': 1}, 'hold'], [4.75, {'a': 0}, 'hold'], [4.883, {'a': 1}, 'hold'], [4.928, {'a': 0}, 'hold']]},
         {'id': 'w6_1', 'z': -24, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f6', 'keys': [[0, {'a': 0}, 'hold'], [3.326, {'a': 1}, 'hold'], [3.371, {'a': 0}, 'hold'], [3.415, {'a': 1}, 'hold'], [3.46, {'a': 0}, 'hold'], [3.504, {'a': 1}, 'hold'], [3.549, {'a': 0}, 'hold'], [3.593, {'a': 1}, 'hold'], [3.638, {'a': 0}, 'hold'], [3.682, {'a': 1}, 'hold'], [3.727, {'a': 0}, 'hold'], [3.771, {'a': 1}, 'hold'], [3.816, {'a': 0}, 'hold'], [3.86, {'a': 1}, 'hold'], [3.905, {'a': 0}, 'hold'], [3.949, {'a': 1}, 'hold'], [3.994, {'a': 0}, 'hold'], [4.038, {'a': 1}, 'hold'], [4.083, {'a': 0}, 'hold'], [4.127, {'a': 1}, 'hold'], [4.172, {'a': 0}, 'hold'], [4.216, {'a': 1}, 'hold'], [4.261, {'a': 0}, 'hold'], [4.305, {'a': 1}, 'hold'], [4.35, {'a': 0}, 'hold'], [4.394, {'a': 1}, 'hold'], [4.439, {'a': 0}, 'hold'], [4.483, {'a': 1}, 'hold'], [4.528, {'a': 0}, 'hold'], [4.572, {'a': 1}, 'hold'], [4.617, {'a': 0}, 'hold'], [4.661, {'a': 1}, 'hold'], [4.705, {'a': 0}, 'hold'], [4.75, {'a': 1}, 'hold'], [4.794, {'a': 0}, 'hold'], [4.839, {'a': 1}, 'hold'], [4.883, {'a': 0}, 'hold'], [4.928, {'a': 1}, 'hold'], [4.972, {'a': 0}, 'hold']]},
         {'id': 'w6_2', 'z': -24, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f6', 'keys': [[0, {'a': 0}, 'hold'], [3.371, {'a': 1}, 'hold'], [3.415, {'a': 0}, 'hold'], [3.549, {'a': 1}, 'hold'], [3.593, {'a': 0}, 'hold'], [3.727, {'a': 1}, 'hold'], [3.771, {'a': 0}, 'hold'], [3.905, {'a': 1}, 'hold'], [3.949, {'a': 0}, 'hold'], [4.083, {'a': 1}, 'hold'], [4.127, {'a': 0}, 'hold'], [4.261, {'a': 1}, 'hold'], [4.305, {'a': 0}, 'hold'], [4.439, {'a': 1}, 'hold'], [4.483, {'a': 0}, 'hold'], [4.617, {'a': 1}, 'hold'], [4.661, {'a': 0}, 'hold'], [4.794, {'a': 1}, 'hold'], [4.839, {'a': 0}, 'hold'], [4.972, {'a': 1}, 'hold'], [5.017, {'a': 0}, 'hold']]},
         {'id': 'c7', 'z': -33, 'x': 0.2, 'keys': [[0, {'y': 1.2, 'sy': 1}, 'hold'], [3.219, {'sy': 1}, 'hold'], [3.309, {'sy': 0.8}, 'out'], [0, {'sx': 1}, 'hold']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 1.51, 'ph': 7}, {'p': 'sy', 'amp': 0.02, 'f': 2.1, 'ph': 7}]},
         {'id': 'c7schau', 'z': -33, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'c7', 'keys': [[0, {'a': 1}, 'hold'], [1.28, {'a': 0}, 'hold'], [1.62, {'a': 1}, 'hold'], [2.55, {'a': 0}, 'hold'], [2.95, {'a': 1}, 'hold'], [3.12, {'a': 0}, 'hold']]},
         {'id': 'c7ruf', 'z': -33, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'c7', 'keys': [[0, {'a': 0}, 'hold'], [1.28, {'a': 1}, 'hold'], [1.62, {'a': 0}, 'hold'], [2.55, {'a': 1}, 'hold'], [2.95, {'a': 0}, 'hold'], [3.12, {'a': 1}, 'hold'], [3.329, {'a': 0}, 'hold']]},
         {'id': 'f7', 'z': -23, 'keys': [[0, {'x': 0.2, 'y': 1.3, 's': 0.84, 'flip': -1}, 'hold'], [3.459, {'x': -1.287, 'y': 0.454, 'flip': -1, 's': 0.818}, 'lin'], [3.589, {'x': -2.221, 'y': 1.143, 'flip': -1, 's': 0.795}, 'lin'], [3.719, {'x': -2.254, 'y': 2.002, 'flip': -1, 's': 0.773}, 'lin'], [3.849, {'x': -1.373, 'y': 2.711, 'flip': 1, 's': 0.75}, 'lin'], [3.979, {'x': 0.094, 'y': 3.007, 'flip': 1, 's': 0.728}, 'lin'], [4.109, {'x': 1.6, 'y': 2.779, 'flip': 1, 's': 0.706}, 'lin'], [4.239, {'x': 2.585, 'y': 2.112, 'flip': 1, 's': 0.683}, 'lin'], [4.369, {'x': 2.682, 'y': 1.255, 'flip': 1, 's': 0.661}, 'lin'], [5.069, {'x': 7.2, 'y': 3.2, 's': 0.448, 'flip': 1}, 'in']], 'wobble': [{'p': 'rot', 'amp': 7, 'f': 2.3, 'ph': 7}]},
         {'id': 'w7_0', 'z': -23, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f7', 'keys': [[0, {'a': 0}, 'hold'], [3.329, {'a': 1}, 'hold'], [3.372, {'a': 0}, 'hold'], [3.5, {'a': 1}, 'hold'], [3.543, {'a': 0}, 'hold'], [3.671, {'a': 1}, 'hold'], [3.714, {'a': 0}, 'hold'], [3.843, {'a': 1}, 'hold'], [3.886, {'a': 0}, 'hold'], [4.014, {'a': 1}, 'hold'], [4.057, {'a': 0}, 'hold'], [4.185, {'a': 1}, 'hold'], [4.228, {'a': 0}, 'hold'], [4.356, {'a': 1}, 'hold'], [4.399, {'a': 0}, 'hold'], [4.528, {'a': 1}, 'hold'], [4.57, {'a': 0}, 'hold'], [4.699, {'a': 1}, 'hold'], [4.742, {'a': 0}, 'hold'], [4.87, {'a': 1}, 'hold'], [4.913, {'a': 0}, 'hold'], [5.041, {'a': 1}, 'hold'], [5.069, {'a': 0}, 'hold']]},
         {'id': 'w7_1', 'z': -23, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f7', 'keys': [[0, {'a': 0}, 'hold'], [3.372, {'a': 1}, 'hold'], [3.415, {'a': 0}, 'hold'], [3.457, {'a': 1}, 'hold'], [3.5, {'a': 0}, 'hold'], [3.543, {'a': 1}, 'hold'], [3.586, {'a': 0}, 'hold'], [3.629, {'a': 1}, 'hold'], [3.671, {'a': 0}, 'hold'], [3.714, {'a': 1}, 'hold'], [3.757, {'a': 0}, 'hold'], [3.8, {'a': 1}, 'hold'], [3.843, {'a': 0}, 'hold'], [3.886, {'a': 1}, 'hold'], [3.928, {'a': 0}, 'hold'], [3.971, {'a': 1}, 'hold'], [4.014, {'a': 0}, 'hold'], [4.057, {'a': 1}, 'hold'], [4.1, {'a': 0}, 'hold'], [4.142, {'a': 1}, 'hold'], [4.185, {'a': 0}, 'hold'], [4.228, {'a': 1}, 'hold'], [4.271, {'a': 0}, 'hold'], [4.314, {'a': 1}, 'hold'], [4.356, {'a': 0}, 'hold'], [4.399, {'a': 1}, 'hold'], [4.442, {'a': 0}, 'hold'], [4.485, {'a': 1}, 'hold'], [4.528, {'a': 0}, 'hold'], [4.57, {'a': 1}, 'hold'], [4.613, {'a': 0}, 'hold'], [4.656, {'a': 1}, 'hold'], [4.699, {'a': 0}, 'hold'], [4.742, {'a': 1}, 'hold'], [4.784, {'a': 0}, 'hold'], [4.827, {'a': 1}, 'hold'], [4.87, {'a': 0}, 'hold'], [4.913, {'a': 1}, 'hold'], [4.956, {'a': 0}, 'hold'], [4.999, {'a': 1}, 'hold'], [5.041, {'a': 0}, 'hold']]},
         {'id': 'w7_2', 'z': -23, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'f7', 'keys': [[0, {'a': 0}, 'hold'], [3.415, {'a': 1}, 'hold'], [3.457, {'a': 0}, 'hold'], [3.586, {'a': 1}, 'hold'], [3.629, {'a': 0}, 'hold'], [3.757, {'a': 1}, 'hold'], [3.8, {'a': 0}, 'hold'], [3.928, {'a': 1}, 'hold'], [3.971, {'a': 0}, 'hold'], [4.1, {'a': 1}, 'hold'], [4.142, {'a': 0}, 'hold'], [4.271, {'a': 1}, 'hold'], [4.314, {'a': 0}, 'hold'], [4.442, {'a': 1}, 'hold'], [4.485, {'a': 0}, 'hold'], [4.613, {'a': 1}, 'hold'], [4.656, {'a': 0}, 'hold'], [4.784, {'a': 1}, 'hold'], [4.827, {'a': 0}, 'hold'], [4.956, {'a': 1}, 'hold'], [4.999, {'a': 0}, 'hold']]},
         {'id': 'wig', 'z': -28, 'sprite': 'gy_eject_raven_wig.png', 'pivot': [0.49512, 0.41266], 's': 1.0, 'keys': [[0, {'x': 0.285, 'y': 1.83, 'rot': 0}, 'hold'], [3.219, {'y': 1.83}, 'hold'], [3.309, {'y': 1.72}, 'out'], [3.489, {'x': 0.32, 'y': 2.16, 'rot': -18}, 'out'], [3.879, {'x': 0.54, 'y': 1.6, 'rot': 22}, 'io'], [4.279, {'x': 0.22, 'y': 0.75, 'rot': -24}, 'io'], [4.679, {'x': 0.6, 'y': -0.25, 'rot': 16}, 'io'], [5.029, {'x': 0.42, 'y': -1.62, 'rot': -9, 'sy': 1}, 'in'], [5.089, {'sy': 0.72}, 'out'], [5.229, {'sy': 1}, 'back']], 'wobble': [{'p': 'rot', 'amp': 1.6, 'f': 1.51, 'ph': 7, 't0': 0, 't1': 3.1}]},
         {'id': 'owl-1', 'sprite': 'villa_eject_mote.png', 'z': -50, 'x': -0.087, 'y': -0.165, 's': 0.62, 'tint': '#ffd24a', 'keys': [[0, {'sy': 0.12}, 'hold'], [0.62, {'sy': 0.12}, 'hold'], [0.7, {'sy': 1}, 'out'], [1.75, {'sy': 1}, 'hold'], [1.8, {'sy': 0.1}, 'in'], [1.88, {'sy': 1}, 'out'], [2.95, {'sy': 1}, 'hold'], [3.02, {'sy': 0.1}, 'in'], [3.1, {'sy': 1.25}, 'out'], [4.4, {'sy': 1}, 'io'], [5.0, {'sy': 1}, 'hold'], [5.05, {'sy': 0.1}, 'in'], [5.13, {'sy': 1}, 'out'], [6.12, {'sy': 1}, 'hold'], [6.2, {'sy': 1.2}, 'out']]},
         {'id': 'owlP-1', 'sprite': 'villa_eject_mote.png', 'z': -49, 'x': -0.087, 'y': -0.165, 's': 0.27, 'tint': '#1a1010', 'keys': [[0, {'sy': 0.12}, 'hold'], [0.62, {'sy': 0.12}, 'hold'], [0.7, {'sy': 1}, 'out'], [1.75, {'sy': 1}, 'hold'], [1.8, {'sy': 0.1}, 'in'], [1.88, {'sy': 1}, 'out'], [2.95, {'sy': 1}, 'hold'], [3.02, {'sy': 0.1}, 'in'], [3.1, {'sy': 1.25}, 'out'], [4.4, {'sy': 1}, 'io'], [5.0, {'sy': 1}, 'hold'], [5.05, {'sy': 0.1}, 'in'], [5.13, {'sy': 1}, 'out'], [6.12, {'sy': 1}, 'hold'], [6.2, {'sy': 1.2}, 'out']]},
         {'id': 'owl1', 'sprite': 'villa_eject_mote.png', 'z': -50, 'x': 0.047, 'y': -0.165, 's': 0.62, 'tint': '#ffd24a', 'keys': [[0, {'sy': 0.12}, 'hold'], [0.62, {'sy': 0.12}, 'hold'], [0.7, {'sy': 1}, 'out'], [1.75, {'sy': 1}, 'hold'], [1.8, {'sy': 0.1}, 'in'], [1.88, {'sy': 1}, 'out'], [2.95, {'sy': 1}, 'hold'], [3.02, {'sy': 0.1}, 'in'], [3.1, {'sy': 1.25}, 'out'], [4.4, {'sy': 1}, 'io'], [5.0, {'sy': 1}, 'hold'], [5.05, {'sy': 0.1}, 'in'], [5.13, {'sy': 1}, 'out'], [6.12, {'sy': 1}, 'hold'], [6.2, {'sy': 1.2}, 'out']]},
         {'id': 'owlP1', 'sprite': 'villa_eject_mote.png', 'z': -49, 'x': 0.047, 'y': -0.165, 's': 0.27, 'tint': '#1a1010', 'keys': [[0, {'sy': 0.12}, 'hold'], [0.62, {'sy': 0.12}, 'hold'], [0.7, {'sy': 1}, 'out'], [1.75, {'sy': 1}, 'hold'], [1.8, {'sy': 0.1}, 'in'], [1.88, {'sy': 1}, 'out'], [2.95, {'sy': 1}, 'hold'], [3.02, {'sy': 0.1}, 'in'], [3.1, {'sy': 1.25}, 'out'], [4.4, {'sy': 1}, 'io'], [5.0, {'sy': 1}, 'hold'], [5.05, {'sy': 0.1}, 'in'], [5.13, {'sy': 1}, 'out'], [6.12, {'sy': 1}, 'hold'], [6.2, {'sy': 1.2}, 'out']]},
         {'id': 'lampGlow', 'sprite': 'villa_eject_glow.png', 'z': -90, 'sx': 1.4, 'sy': 1.4, 'tint': '#ffc070', 'x': -3.05, 'y': 0.06, 'a': 0.3, 'flicker': {'amp': 0.3, 'f': 4.6}, 's': 1.7969},
         {'id': 'pump0', 'sprite': 'villa_eject_glow.png', 'z': -89, 'sx': 1.3, 'sy': 0.715, 'tint': '#ff9a3a', 'x': 1.42, 'y': -1.75, 'a': 0.3, 'flicker': {'amp': 0.4, 'f': 3.4}, 's': 1.7969},
         {'id': 'pump1', 'sprite': 'villa_eject_glow.png', 'z': -89, 'sx': 1.1, 'sy': 0.605, 'tint': '#ff9a3a', 'x': -1.62, 'y': -1.98, 'a': 0.3, 'flicker': {'amp': 0.4, 'f': 4.4}, 's': 1.7969},
         {'id': 'back', 'z': -20, 'keys': [[0, {'x': 6.5, 'y': 3.4, 's': 0.56, 'flip': -1}, 'hold'], [5.85, {'x': -0.5, 'y': 2.1, 's': 0.84}, 'out']]},
         {'id': 'backW0', 'z': -20, 'sprite': 'gy_eject_raven_fly_up.png', 'pivot': [0.49296, 0.12632], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'back', 'keys': [[0, {'a': 0}, 'hold'], [5.16, {'a': 1}, 'hold'], [5.212, {'a': 0}, 'hold'], [5.368, {'a': 1}, 'hold'], [5.42, {'a': 0}, 'hold'], [5.577, {'a': 1}, 'hold'], [5.629, {'a': 0}, 'hold'], [5.785, {'a': 1}, 'hold'], [5.837, {'a': 0}, 'hold']]},
         {'id': 'backW1', 'z': -20, 'sprite': 'gy_eject_raven_fly_mid.png', 'pivot': [0.49296, 0.16901], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'back', 'keys': [[0, {'a': 0}, 'hold'], [5.212, {'a': 1}, 'hold'], [5.264, {'a': 0}, 'hold'], [5.316, {'a': 1}, 'hold'], [5.368, {'a': 0}, 'hold'], [5.42, {'a': 1}, 'hold'], [5.473, {'a': 0}, 'hold'], [5.525, {'a': 1}, 'hold'], [5.577, {'a': 0}, 'hold'], [5.629, {'a': 1}, 'hold'], [5.681, {'a': 0}, 'hold'], [5.733, {'a': 1}, 'hold'], [5.785, {'a': 0}, 'hold'], [5.837, {'a': 1}, 'hold'], [5.86, {'a': 0}, 'hold']]},
         {'id': 'backW2', 'z': -20, 'sprite': 'gy_eject_raven_fly_down.png', 'pivot': [0.49296, 0.80874], 's': 1.42953, 'x': 0, 'y': 0, 'parent': 'back', 'keys': [[0, {'a': 0}, 'hold'], [5.264, {'a': 1}, 'hold'], [5.316, {'a': 0}, 'hold'], [5.473, {'a': 1}, 'hold'], [5.525, {'a': 0}, 'hold'], [5.681, {'a': 1}, 'hold'], [5.733, {'a': 0}, 'hold']]},
         {'id': 'backSit', 'z': -19, 'x': -0.55, 'y': 1.92, 'keys': [[0, {'sx': -1, 'sy': 1}, 'hold'], [5.86, {'sy': 0.8}, 'hold'], [5.96, {'sy': 1.06}, 'out'], [6.06, {'sy': 1}, 'io'], [6.51, {'sx': 1}, 'hold']]},
         {'id': 'backS', 'z': -19, 'sprite': 'gy_eject_raven_sit.png', 'pivot': [0.56727, 0.08209], 's': 1.25, 'x': 0, 'y': 0, 'parent': 'backSit', 'keys': [[0, {'a': 0}, 'hold'], [5.86, {'a': 1}, 'hold'], [6.2, {'a': 0}, 'hold'], [6.51, {'a': 1}, 'hold']]},
         {'id': 'backC', 'z': -19, 'sprite': 'gy_eject_raven_caw.png', 'pivot': [0.54971, 0.08029], 's': 1.24818, 'x': 0, 'y': 0, 'parent': 'backSit', 'keys': [[0, {'a': 0}, 'hold'], [6.2, {'a': 1}, 'hold'], [6.36, {'a': 0}, 'hold']]},
         {'id': 'backL', 'z': -19, 'sprite': 'gy_eject_raven_look.png', 'pivot': [0.69851, 0.08209], 's': 1.25234, 'x': 0, 'y': 0, 'parent': 'backSit', 'keys': [[0, {'a': 0}, 'hold'], [6.36, {'a': 1}, 'hold'], [6.51, {'a': 0}, 'hold']]},
     ],
     'player': {'keys': [[0, {'x': 0, 'y': -0.75}, 'hold']]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -50, 't0': 0, 't1': 6.6, 'rate': 4, 'area': [-5, -1.5, 5, 1.5], 'vel': [-0.08, -0.04, 0.08, 0.08], 'life': [3, 5], 'size': [0.03, 0.06], 'tint': '#c8d4ea', 'a': 0.45},
         {'sprite': 'villa_eject_leaf.png', 'z': 10, 't0': 2.9, 't1': 3.7, 'rate': 14, 'area': [-6.0, -1.8, -4.8, 1.2], 'vel': [3.0, -0.4, 5.5, 0.8], 'drag': 0.4, 'life': [1.4, 2.2], 'size': [0.1, 0.18], 'spin': [-500, 500], 'tint': '#c07a40', 'a': 0.9},
         {'sprite': 'villa_eject_leaf.png', 'z': -10, 'burst': 3.3, 'n': 14, 'area': [-3.0, 0.4, 2.7, 2.6], 'vel': [-0.3, -0.3, 0.3, 0.1], 'drag': 0.9, 'life': [2.0, 3.2], 'size': [0.07, 0.12], 'spin': [-200, 200], 'tint': '#2a2d44', 'a': 0.95},
     ],
     'events': [
         {'t': 0.7, 'sound': 'owl', 'vol': 0.45},
         {'t': 1.3, 'sound': 'twig', 'vol': 0.25},
         {'t': 2.1, 'sound': 'creak', 'vol': 0.3},
         {'t': 2.6, 'sound': 'twig', 'vol': 0.2},
         {'t': 3.1, 'flash': ['#dfe8ff', 0.5, 0.35]},
         {'t': 3.15, 'sound': 'thunder', 'vol': 0.7},
         {'t': 3.1, 'sound': 'rush', 'vol': 0.5},
         {'t': 3.25, 'sound': 'whoosh', 'vol': 0.8},
         {'t': 3.4, 'sound': 'whoosh', 'vol': 0.6},
         {'t': 3.3, 'shake': [0.3, 0.03]},
         {'t': 5.86, 'sound': 'twig', 'vol': 0.35},
         {'t': 6.2, 'sound': 'owl', 'vol': 0.3},
     ],
    },
    {
     'id': 'special_sadako',
     'map': 'graveyard',
     'title': 'Sadako kehrt heim',
     'length': 8.5,
     'text': [1.3, 2.6],
     'bounds': [12, 6.8],
     'camera': [[0, {'z': 1.05, 'x': -0.8, 'y': -0.2}, 'lin'], [2.3, {'z': 1.1, 'x': 0.1, 'y': -0.2}, 'io'], [3.6, {'z': 1.2, 'x': 0.5, 'y': -0.6}, 'out'], [4.6, {'z': 1.24, 'x': 0.6, 'y': -0.7}, 'io'], [6.0, {'z': 1.3, 'x': 0.5, 'y': -0.6}, 'io'], [7.31, {'z': 1.55, 'x': 0.3, 'y': -1.25}, 'in'], [8.5, {'z': 1.6, 'x': 0.3, 'y': -1.25}, 'io']],
     'objects': [
         {'id': 'bg', 'sprite': 'gy_eject_wellhouse_bg.jpg', 'z': -100},
         {'id': 'lantern', 'sprite': 'villa_eject_glow.png', 'z': -91, 'x': -4.4, 'y': 1.0, 'sx': 2.2, 'sy': 2.1, 'tint': '#ffc274', 'keys': [[0, {'a': 0.45}, 'io'], [3.9, {'a': 0.45}, 'hold'], [3.95, {'a': 0.1}, 'hold'], [4.02, {'a': 0.4}, 'hold'], [4.08, {'a': 0.05}, 'hold'], [4.12, {'a': 0.3}, 'hold'], [4.16, {'a': 0}, 'hold']], 'flicker': {'amp': 0.3, 'f': 6}, 's': 1.7969},
         {'id': 'moonbeam', 'sprite': 'villa_eject_glow.png', 'z': -88, 'x': 0.4, 'y': -1.5, 'sx': 3.2, 'sy': 0.9, 'tint': '#b8c8f0', 'a': 0.2, 'flicker': {'amp': 0.12, 'f': 0.4}, 's': 1.7969},
         {'id': 'ripple', 'sprite': 'villa_eject_ripple.png', 'z': -11, 'x': 0.6, 'y': -0.77, 'tint': '#a8c0e8', 'keys': [[0, {'a': 0, 'sx': 0.2, 'sy': 0.12}, 'hold'], [3.62, {'a': 0}, 'hold'], [3.64, {'a': 0.8}, 'hold'], [4.4, {'a': 0, 'sx': 0.9, 'sy': 0.3}, 'out']]},
         {'id': 'dark', 'sprite': 'villa_eject_px.png', 'z': 40, 's': 100, 'tint': '#000000', 'screen': True, 'keys': [[0, {'a': 0}, 'hold'], [7.36, {'a': 0}, 'hold'], [7.43, {'a': 1}, 'lin']]},
         {'id': 'static', 'sprite': 'gy_eject_static.png', 'z': 45, 'screen': True, 'sx': 3.6, 'sy': 3.6, 'keys': [[0, {'a': 0.75}, 'hold'], [0.15, {'a': 0.45}, 'hold'], [0.22, {'a': 0.6}, 'hold'], [0.5, {'a': 0}, 'in'], [4.2, {'a': 0}, 'hold'], [4.22, {'a': 0.35}, 'hold'], [4.32, {'a': 0.05}, 'hold'], [4.36, {'a': 0.28}, 'hold'], [4.45, {'a': 0}, 'hold'], [5.17, {'a': 0.036}, 'hold'], [5.19, {'a': 0.072}, 'hold'], [5.36, {'a': 0.062}, 'hold'], [5.38, {'a': 0.124}, 'hold'], [5.55, {'a': 0.088}, 'hold'], [5.57, {'a': 0.176}, 'hold'], [5.74, {'a': 0.114}, 'hold'], [5.76, {'a': 0.228}, 'hold'], [5.93, {'a': 0.14}, 'hold'], [5.95, {'a': 0.28}, 'hold'], [6.12, {'a': 0.166}, 'hold'], [6.14, {'a': 0.332}, 'hold'], [6.31, {'a': 0.192}, 'hold'], [6.33, {'a': 0.384}, 'hold'], [6.5, {'a': 0.218}, 'hold'], [6.52, {'a': 0.436}, 'hold'], [6.69, {'a': 0.244}, 'hold'], [6.71, {'a': 0.488}, 'hold'], [6.88, {'a': 0.27}, 'hold'], [6.9, {'a': 0.54}, 'hold'], [7.07, {'a': 0.296}, 'hold'], [7.09, {'a': 0.592}, 'hold'], [7.31, {'a': 0.9}, 'hold'], [7.41, {'a': 1.0}, 'lin'], [7.91, {'a': 1.0}, 'hold'], [8.21, {'a': 0.25}, 'lin']], 'wobble': [{'p': 'x', 'amp': 0.18, 'f': 23}, {'p': 'y', 'amp': 0.14, 'f': 17, 'ph': 1}]},
         {'id': 'roll', 'sprite': 'villa_eject_px.png', 'z': 46, 'screen': True, 'sx': 80, 'sy': 2.2, 'tint': '#ffffff', 'keys': [[0, {'y': 3.3, 'a': 0.08}, 'hold'], [0.01, {'y': 3.3}, 'hold'], [1.4, {'y': -3.3}, 'lin'], [1.41, {'y': 3.3}, 'hold'], [2.8, {'y': -3.3}, 'lin'], [2.81, {'y': 3.3}, 'hold'], [4.2, {'y': -3.3}, 'lin'], [4.21, {'y': 3.3}, 'hold'], [5.6, {'y': -3.3}, 'lin'], [5.61, {'y': 3.3}, 'hold'], [7.0, {'y': -3.3}, 'lin'], [7.01, {'y': 3.3}, 'hold'], [8.4, {'y': -3.3}, 'lin']]},
         {'id': 'lanternDark', 'sprite': 'villa_eject_glow.png', 'z': -90, 'sx': 6.4, 'sy': 6.0, 'tint': '#060916', 'x': -4.4, 'y': 0.9, 'keys': [[0, {'a': 0}, 'hold'], [3.95, {'a': 0.5}, 'hold'], [4.02, {'a': 0.1}, 'hold'], [4.08, {'a': 0.56}, 'hold'], [4.12, {'a': 0.2}, 'hold'], [4.16, {'a': 0.72}, 'hold']], 's': 1.7969},
         {'id': 'lanternDark2', 'sprite': 'villa_eject_glow.png', 'z': -89, 'sx': 1.5, 'sy': 1.4, 'tint': '#060916', 'x': -4.4, 'y': 0.62, 'keys': [[0, {'a': 0}, 'hold'], [3.95, {'a': 0.5}, 'hold'], [4.02, {'a': 0.1}, 'hold'], [4.08, {'a': 0.56}, 'hold'], [4.12, {'a': 0.2}, 'hold'], [4.16, {'a': 0.72}, 'hold']], 's': 1.7969},
         {'id': 'bucket', 'z': -12, 'sprite': 'gy_eject_bucket.png', 'pivot': [0.5, 0.96015], 's': 1.10638, 'x': 0.6, 'y': 1.5, 'keys': [[0, {'rot': 0}, 'hold'], [2.34, {'rot': 0}, 'hold'], [2.55, {'rot': 9}, 'out'], [2.95, {'rot': -7}, 'io'], [3.35, {'rot': 5}, 'io'], [3.5, {'rot': -11}, 'out'], [3.95, {'rot': 8}, 'io'], [4.4, {'rot': -5}, 'io'], [4.88, {'rot': 3}, 'io'], [4.95, {'rot': -8}, 'out'], [5.35, {'rot': 7}, 'io'], [5.8, {'rot': -9}, 'io'], [6.25, {'rot': 6}, 'io'], [6.8, {'rot': -3}, 'io'], [7.4, {'rot': 0}, 'io']], 'wobble': [{'p': 'rot', 'amp': 1.2, 'f': 0.5}]},
         {'id': 'wellFront', 'z': 10, 'sprite': 'gy_eject_well_front.png', 'pivot': [0.5, 1], 's': 1.0, 'x': 0.5972, 'y': -0.5778, 'keys': [[0, {'a': 1}, 'hold'], [5.95, {'a': 1}, 'hold'], [5.96, {'a': 0}, 'hold']]},
         {'id': 'hair', 'z': 11, 'sprite': 'gy_eject_hair.png', 'pivot': [0.49673, 0.83431], 's': 1.11273, 'x': 0.6, 'y': -0.895, 'keys': [[0, {'a': 0, 'sy': 0.02}, 'hold'], [4.56, {'a': 1, 'sy': 0.02}, 'hold'], [4.7, {'sy': 1.1}, 'out'], [4.8, {'sy': 0.88}, 'in'], [4.9, {'sy': 0.98}, 'io'], [5.3, {'sy': 0.98}, 'hold'], [5.38, {'sy': 0.9}, 'out'], [5.5, {'sy': 0.96}, 'io'], [5.62, {'sy': 0.96, 'a': 1}, 'hold'], [5.78, {'a': 0, 'sy': 0.35}, 'in']], 'wobble': [{'p': 'sx', 'amp': 0.03, 'f': 1.1, 't0': 4.8, 't1': 5.7}, {'p': 'rot', 'amp': 1.4, 'f': 0.8, 't0': 4.8, 't1': 5.7}]},
         {'id': 'hand0', 'z': 12, 'sprite': 'gy_eject_pale_hand.png', 'pivot': [0.43361, 0.67015], 's': 1.0, 'x': -0.2, 'rot': 9, 'keys': [[0, {'a': 0, 'y': -1.255, 'sy': 1.2, 'sx': 1}, 'hold'], [4.88, {'a': 1, 'y': -1.055, 'sy': 1.25}, 'hold'], [4.94, {'y': -0.795, 'sy': 1.12}, 'out'], [5.01, {'y': -0.955, 'sy': 0.84}, 'in'], [5.1, {'sy': 1.04}, 'out'], [5.18, {'sy': 1}, 'io'], [5.42, {'sy': 1}, 'hold'], [5.48, {'sy': 0.9}, 'out'], [5.6, {'sy': 1}, 'io'], [5.72, {'a': 1, 'y': -0.955}, 'hold'], [5.86, {'a': 0, 'y': -1.115}, 'in']]},
         {'id': 'hand1', 'z': 12, 'sprite': 'gy_eject_pale_hand.png', 'pivot': [0.43361, 0.67015], 's': 1.0, 'x': 1.42, 'rot': -9, 'keys': [[0, {'a': 0, 'y': -1.255, 'sy': 1.2, 'sx': -1}, 'hold'], [5.05, {'a': 1, 'y': -1.055, 'sy': 1.25}, 'hold'], [5.11, {'y': -0.795, 'sy': 1.12}, 'out'], [5.18, {'y': -0.955, 'sy': 0.84}, 'in'], [5.27, {'sy': 1.04}, 'out'], [5.35, {'sy': 1}, 'io'], [5.42, {'sy': 1}, 'hold'], [5.48, {'sy': 0.9}, 'out'], [5.6, {'sy': 1}, 'io'], [5.72, {'a': 1, 'y': -0.955}, 'hold'], [5.86, {'a': 0, 'y': -1.115}, 'in']]},
     ],
     'player': {'hide': 7.43, 'keys': [[0, {'x': -6.6, 'y': -0.75, 'rot': 0, 's': 1, 'sx': 1, 'sy': 1, 'a': 1, 'flip': 1}, 'lin'], [1.8, {'x': -1.15}, 'out'], [2.0, {'x': -1.15, 'y': -0.75}, 'hold'], [2.16, {'y': 0.2}, 'out'], [2.35, {'x': 0.6}, 'io'], [2.35, {'y': 0.02}, 'in'], [2.42, {'sx': 1.08, 'sy': 0.9}, 'out'], [2.55, {'sx': 1, 'sy': 1}, 'io'], [2.7, {'flip': -1}, 'hold'], [2.95, {'flip': 1}, 'hold'], [3.15, {'y': 0.02}, 'hold'], [3.15, {'s': 1}, 'hold'], [3.42, {'y': -1.42, 's': 0.5}, 'in'], [3.42, {'a': 0}, 'hold'], [5.08, {'s': 1}, 'hold'], [5.09, {'a': 0}, 'hold'], [5.1, {'a': 1}, 'hold'], [5.1, {'x': 0.6, 'y': -1.3, 'rot': 0, 's': 0.55}, 'hold'], [5.22, {'x': 0.6, 'y': -1.32, 'rot': 0, 's': 1.0}, 'lin'], [5.29, {'x': 0.6, 'y': -1.0, 'rot': -6}, 'out'], [5.41, {'x': 0.6, 'y': -1.0, 'rot': -6}, 'lin'], [5.48, {'x': 0.65, 'y': -0.62, 'rot': -14}, 'out'], [5.6, {'x': 0.65, 'y': -0.62, 'rot': -14}, 'lin'], [5.67, {'x': 0.65, 'y': -0.28, 'rot': -30}, 'out'], [5.79, {'x': 0.65, 'y': -0.28, 'rot': -30}, 'lin'], [5.86, {'x': 0.6, 'y': 0.0, 'rot': -62}, 'out'], [5.98, {'x': 0.6, 'y': 0.0, 'rot': -62}, 'lin'], [6.05, {'x': 0.55, 'y': -0.4, 'rot': -78, 's': 1.1}, 'out'], [6.17, {'x': 0.55, 'y': -0.4, 'rot': -78, 's': 1.1}, 'lin'], [6.24, {'x': 0.5, 'y': -1.0, 'rot': -64, 's': 1.22}, 'out'], [6.36, {'x': 0.5, 'y': -1.0, 'rot': -64, 's': 1.22}, 'lin'], [6.43, {'x': 0.45, 'y': -1.55, 'rot': -44, 's': 1.42}, 'out'], [6.55, {'x': 0.45, 'y': -1.55, 'rot': -44, 's': 1.42}, 'lin'], [6.62, {'x': 0.4, 'y': -1.9, 'rot': -26, 's': 1.75}, 'out'], [6.74, {'x': 0.4, 'y': -1.9, 'rot': -26, 's': 1.75}, 'lin'], [6.81, {'x': 0.35, 'y': -2.05, 'rot': -12, 's': 2.3}, 'out'], [6.93, {'x': 0.35, 'y': -2.05, 'rot': -12, 's': 2.3}, 'lin'], [7.0, {'x': 0.3, 'y': -2.0, 'rot': -4, 's': 3.2}, 'out'], [7.12, {'x': 0.3, 'y': -2.0, 'rot': -4, 's': 3.2}, 'lin'], [7.19, {'x': 0.25, 'y': -1.85, 'rot': 0, 's': 4.4}, 'out']], 'wobble': [{'p': 'y', 'amp': 0.05, 'f': 2.2, 't0': 0, 't1': 1.8}, {'p': 'x', 'amp': 0.02, 'f': 19, 't0': 5.1, 't1': 7.31}]},
     'emitters': [
         {'sprite': 'villa_eject_mote.png', 'z': -50, 't0': 0, 't1': 8.5, 'rate': 4, 'area': [-0.9, -1.5, 3.1, 1.5], 'vel': [-0.05, -0.08, 0.05, 0.05], 'life': [3, 5], 'size': [0.03, 0.06], 'tint': '#c8d4ea', 'a': 0.5},
         {'sprite': 'villa_eject_droplet.png', 'z': -9, 'burst': 3.62, 'n': 9, 'area': [0.3, -0.6, 0.9, -0.5], 'vel': [-0.9, 1.6, 0.9, 3.2], 'acc': [0, -10], 'life': [0.4, 0.7], 'size': [0.05, 0.1], 'tint': '#c0d4f0', 'a': 0.85, 'stretch': True},
         {'sprite': 'villa_eject_droplet.png', 'z': 13, 't0': 4.8, 't1': 5.8, 'rate': 7, 'area': [-0.1, -1.905, 1.3, -1.755], 'vel': [0, -0.4, 0, -0.2], 'acc': [0, -7], 'life': [0.3, 0.5], 'size': [0.04, 0.07], 'tint': '#a8c0e0', 'a': 0.8, 'stretch': True},
         {'sprite': 'villa_eject_droplet.png', 'z': -95, 't0': 0, 't1': 8.5, 'rate': 0.8, 'area': [-5.0, 2.95, 5.0, 3.0], 'vel': [0, -0.2, 0, 0], 'acc': [0, -8], 'life': [0.7, 0.8], 'size': [0.03, 0.05], 'tint': '#8aa0c0', 'a': 0.6, 'stretch': True},
         {'sprite': 'villa_eject_puff.png', 'z': 12, 'burst': 4.57, 'n': 3, 'area': [0.0, -0.978, 1.2, -0.778], 'vel': [-0.4, -0.1, 0.4, 0.2], 'drag': 1.6, 'life': [0.5, 0.8], 'size': [0.25, 0.4], 'grow': 0.5, 'tint': '#a8b8d0', 'a': 0.25},
         {'sprite': 'villa_eject_droplet.png', 'z': 13, 'burst': 4.7, 'n': 12, 'area': [-0.2, -1.055, 1.4, -0.855], 'vel': [-1.0, 0.5, 1.0, 1.8], 'acc': [0, -9], 'life': [0.35, 0.6], 'size': [0.05, 0.09], 'tint': '#c0d4f0', 'a': 0.9, 'stretch': True},
     ],
     'events': [
         {'t': 0.0, 'sound': 'zap', 'vol': 0.3},
         {'t': 0.4, 'sound': 'step', 'vol': 0.18},
         {'t': 0.83, 'sound': 'step', 'vol': 0.18},
         {'t': 1.27, 'sound': 'step', 'vol': 0.18},
         {'t': 1.7, 'sound': 'step', 'vol': 0.18},
         {'t': 2.05, 'sound': 'step', 'vol': 0.3},
         {'t': 2.38, 'sound': 'clack', 'vol': 0.4},
         {'t': 2.9, 'sound': 'creak', 'vol': 0.3},
         {'t': 3.2, 'sound': 'whoosh', 'vol': 0.5},
         {'t': 3.64, 'sound': 'splash', 'vol': 0.6},
         {'t': 4.0, 'sound': 'click', 'vol': 0.2},
         {'t': 3.95, 'sound': 'sizzle', 'vol': 0.3},
         {'t': 4.22, 'sound': 'zap', 'vol': 0.35},
         {'t': 4.57, 'sound': 'splash', 'vol': 0.35},
         {'t': 4.6, 'sound': 'growl', 'vol': 0.35},
         {'t': 4.89, 'sound': 'thud', 'vol': 0.5},
         {'t': 5.06, 'sound': 'thud', 'vol': 0.5},
         {'t': 5.29, 'sound': 'twig', 'vol': 0.28},
         {'t': 5.48, 'sound': 'click', 'vol': 0.31},
         {'t': 5.67, 'sound': 'twig', 'vol': 0.34},
         {'t': 5.86, 'sound': 'click', 'vol': 0.37},
         {'t': 6.05, 'sound': 'twig', 'vol': 0.4},
         {'t': 6.24, 'sound': 'click', 'vol': 0.43},
         {'t': 6.43, 'sound': 'twig', 'vol': 0.46},
         {'t': 6.62, 'sound': 'click', 'vol': 0.49},
         {'t': 6.81, 'sound': 'twig', 'vol': 0.52},
         {'t': 7.0, 'sound': 'click', 'vol': 0.55},
         {'t': 7.19, 'sound': 'twig', 'vol': 0.58},
         {'t': 5.4, 'sound': 'growl', 'vol': 0.55},
         {'t': 7.01, 'sound': 'growl', 'vol': 0.75},
         {'t': 7.31, 'sound': 'zap', 'vol': 0.8},
         {'t': 7.31, 'flash': ['#ffffff', 0.6, 0.25]},
         {'t': 7.31, 'shake': [0.3, 0.06]},
     ],
    },
]


def lint():
    errors = 0

    def err(msg):
        nonlocal errors
        errors += 1
        print("  FEHLER:", msg)

    ids = set()
    for sc in SCENES:
        if sc["id"] in ids:
            err(f"doppelte Szene {sc['id']}")
        ids.add(sc["id"])
        if sc.get("map") != "graveyard":
            err(f"{sc['id']}: map {sc.get('map')}")
        obj_ids = set()
        for o in sc["objects"]:
            if o["id"] in obj_ids:
                err(f"{sc['id']}: doppelte Objekt-Id {o['id']}")
            obj_ids.add(o["id"])
        for o in sc["objects"]:
            p = o.get("parent")
            if p and p != "player" and p not in obj_ids:
                err(f"{sc['id']}/{o['id']}: parent {p} unbekannt")
            if p and p != "player" and p in obj_ids and [x["id"] for x in sc["objects"]].index(p) > sc["objects"].index(o):
                err(f"{sc['id']}/{o['id']}: parent {p} steht spaeter in der Liste (Engine kennt ihn dann noch nicht)")
            for w in o.get("wobble", []):
                if w["p"] not in PROPS or "amp" not in w or "f" not in w:
                    err(f"{sc['id']}/{o['id']}: wobble {w}")
            if "flicker" in o and not {"amp", "f"} <= set(o["flicker"]):
                err(f"{sc['id']}/{o['id']}: flicker {o['flicker']}")
            sp = o.get("sprite")
            if sp and not sp.startswith(SPRITE_PREFIX):
                err(f"{sc['id']}/{o['id']}: Sprite {sp}")
        pl = sc["player"]
        if sc.get("skip") and "hide" in pl:
            err(f"{sc['id']}: Skip-Szene mit hide")
        if not sc.get("skip") and "hide" not in pl:
            err(f"{sc['id']}: Spieler-Szene ohne hide")
        if "hide" in pl and pl["hide"] > sc["length"] - 1.0:
            err(f"{sc['id']}: hide {pl['hide']} zu spaet")
        for o in sc["objects"] + [dict(pl, id="player")] + [{"id": "camera", "keys": sc["camera"]}]:
            for t, props, ease in o.get("keys", []):
                if ease not in EASES:
                    err(f"{sc['id']}/{o['id']}: ease {ease}")
                if t < 0 or t > sc["length"] + 0.01:
                    err(f"{sc['id']}/{o['id']}: Key bei {t}s ausserhalb der Szene")
                for pr in props:
                    if pr not in PROPS and not (o["id"] == "camera" and pr == "z"):
                        err(f"{sc['id']}/{o['id']}: Eigenschaft {pr}")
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
        if not ((res / "graveyard_eject" / name).exists() or (res / "villa" / name).exists()):
            err(f"Sprite-Datei fehlt: {name}")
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


# Daempfung aller Effekte (gleiche Werte wie die Villa)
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
