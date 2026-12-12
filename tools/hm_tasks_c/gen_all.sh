#!/bin/bash
# Rohbilder der Gruppe C (Hollowmere Manor, Halloween) mit MiniMax H3 erzeugen; vorhandene werden uebersprungen.
#   bash gen_all.sh [name ...]     ohne Namen alle (Reihenfolge unten: Motivblaetter zuerst, dann Szenen)
# Ablage: TOR Mod/_rework/winter/roh/HC/<name>.png (Protokoll daneben). Danach: python bau_bilder.py
# Neuversuch eines Bildes: Rohbild loeschen und mit anderem Samen starten, z. B. SEED=77 bash gen_all.sh sheet_c1
HERE="$(cd "$(dirname "$0")" && pwd)"
TOR="$(cd "$HERE/../../.." && pwd)"
ROH="$TOR/_rework/winter/roh/HC"
H3="$TOR/_rework/winter/tools/h3.sh"
mkdir -p "$ROH"
declare -A SIZE=(
  [sheet_c1]="1248 832 61" [sheet_c2]="1248 832 62" [ward_front]="1600 512 63"
  [scene_lab]="1248 832 64" [scene_yard]="1248 832 65" [scene_conservatory]="1248 832 66" [scene_camp]="1248 832 67"
  [scene_catering]="1248 832 68" [scene_ritual]="1248 832 69" [warmup_scene]="1248 832 70"
)
NAMES=("$@")
[ ${#NAMES[@]} -eq 0 ] && NAMES=(sheet_c1 sheet_c2 ward_front scene_ritual scene_yard scene_conservatory scene_lab scene_camp scene_catering warmup_scene)
for n in "${NAMES[@]}"; do
  [ -f "$ROH/$n.png" ] && { echo "$n: liegt schon da"; continue; }
  set -- ${SIZE[$n]}
  bash "$H3" HC "$ROH/$n.png" "$HERE/$n.txt" "$1" "$2" "${SEED:-$3}"
done
