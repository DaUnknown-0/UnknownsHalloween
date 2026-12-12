#!/bin/bash
# Alle Rohbilder der Gruppe A (Hollowmere Manor, Halloween) mit MiniMax H3 erzeugen, ueber _rework/winter/tools/h3.sh
# (gemeinsame Sperre). Vorhandene Rohbilder werden uebersprungen; zum Neuerzeugen eines Motivs das Rohbild loeschen.
#   bash gen_all.sh [name ...]     ohne Namen alle, sonst nur diese (z. B. book sigsmall)
HERE="$(cd "$(dirname "$0")" && pwd)"
TOR="$(cd "$HERE/../../.." && pwd)"
H3="$TOR/_rework/winter/tools/h3.sh"
ROH="$TOR/_rework/winter/roh/HA"
mkdir -p "$ROH"
# name breite hoehe seed
LIST="book 1248 832 31
sigsmall 1248 832 32
mix 1248 832 33
sack 1248 832 34
wallsafe 1248 832 35
symbols 1248 832 36
hall 1248 832 37
pipes 1248 832 38
yard 1248 832 39
rail 1600 512 40"
want=" $* "
echo "$LIST" | while read -r name w h seed; do
  [ $# -gt 0 ] && [[ "$want" != *" $name "* ]] && continue
  [ -f "$ROH/$name.png" ] && { echo "$name.png liegt schon da"; continue; }
  bash "$H3" HA "$ROH/$name.png" "$HERE/p_$name.txt" "$w" "$h" "$seed" < /dev/null
done
