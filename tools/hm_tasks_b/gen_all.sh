#!/bin/bash
# Rohbilder der Gruppe B (Hollowmere Manor, Halloween) mit MiniMax H3 erzeugen; vorhandene werden uebersprungen.
#   bash gen_all.sh [name ...]     ohne Namen alle: sheet1 sheet2 scene_circle scene_shaft
# Ablage: TOR Mod/_rework/winter/roh/HB/<name>.png (Protokoll daneben). Danach: python bau_bilder.py
HERE="$(cd "$(dirname "$0")" && pwd)"
TOR="$(cd "$HERE/../../.." && pwd)"
ROH="$TOR/_rework/winter/roh/HB"
H3="$TOR/_rework/winter/tools/h3.sh"
mkdir -p "$ROH"
declare -A SIZE=( [sheet1]="1248 832 41" [sheet2]="1248 832 42" [scene_circle]="1024 1024 43" [scene_shaft]="1024 1024 44" )
NAMES=("$@"); [ ${#NAMES[@]} -eq 0 ] && NAMES=(sheet1 sheet2 scene_circle scene_shaft)
for n in "${NAMES[@]}"; do
  [ -f "$ROH/$n.png" ] && { echo "$n: liegt schon da"; continue; }
  set -- ${SIZE[$n]}
  bash "$H3" HB "$ROH/$n.png" "$HERE/$n.txt" "$1" "$2" "${SEED:-$3}"
done
