#!/bin/bash
# Rohbilder der Gruppe D (Hollowmere Manor, Halloween: chute und bake) mit MiniMax H3 erzeugen; vorhandene werden uebersprungen.
#   bash gen_raw.sh [name ...]     ohne Namen alle (Reihenfolge: Motivblaetter zuerst, dann die Szene)
# Ablage: TOR Mod/_rework/winter/roh/HD/<name>.png (Protokoll daneben). Danach: python make_images.py
# Neuversuch: Rohbild loeschen und mit anderem Samen starten, z. B. SEED=77 bash gen_raw.sh hd_bake_sheet
HERE="$(cd "$(dirname "$0")" && pwd)"
TOR="$(cd "$HERE/../../.." && pwd)"
ROH="$TOR/_rework/winter/roh/HD"
H3="$TOR/_rework/winter/tools/h3.sh"
mkdir -p "$ROH"
declare -A SEEDS=([hd_chute_sheet]=81 [hd_bake_sheet]=82 [hd_scene_fireplace]=83)
NAMES=("$@")
[ ${#NAMES[@]} -eq 0 ] && NAMES=(hd_chute_sheet hd_bake_sheet hd_scene_fireplace)
for n in "${NAMES[@]}"; do
  [ -f "$ROH/$n.png" ] && { echo "$n: liegt schon da"; continue; }
  bash "$H3" HD "$ROH/$n.png" "$HERE/prompts/$n.txt" 1248 832 "${SEED:-${SEEDS[$n]}}"
done
