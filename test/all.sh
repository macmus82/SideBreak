#!/bin/bash
# Everything, two independent halves at the same time, each part on many cores: every move, every way through the menus, each of the two soldiers, every point of the ground (and once more
# from the middle of the stages, with the ground shaking all the time), every piece of every figure, the plug
# pulled at each byte of a save, two consoles, the bot on every stage and giant, whole games. With some blood, with all of it, and the ground once without. all.sh [folder] [camp: whole games too]
cd "$(dirname "$0")/.."; O=${1:-build/round}; case "$O" in /*) ;; *) O="$PWD/$O";; esac; [ -n "$HALF" ] || { rm -rf "$O"; mkdir -p "$O"; cp build/sidebreak.gbc build/code.noi src/sb.h "$O/"; }; P="nice build/venv/bin/python"; bad=0
export SB_BUILD="$O"          # its own copy of the game: the next one can be built meanwhile
if [ -z "$HALF" ]; then                                # each half says what it found when it is done
  HALF=1 test/all.sh "$O" "$2" > "$O/half1.txt" 2>&1 & a=$!; HALF=2 test/all.sh "$O" "$2" > "$O/half2.txt" 2>&1 & b=$!; wait $a || bad=1; wait $b || bad=1; cat "$O/half1.txt" "$O/half2.txt"; exit $bad
fi
say() { if [ "$2" = 0 ]; then echo "ok    $1"; else echo "FAIL  $1"; bad=1; fi; }
if [ $HALF = 1 ]; then
if [ "$2" = camp ]; then MOST=${MOST:-260000} test/camp.sh "$O/sidebreak.gbc" > "$O/camp.txt" 2>&1 & camp=$!; fi
$P test/moves.py "$O/moves" > "$O/moves.txt" 2>&1; r=$?; say "moves: $(grep -c '^ok' "$O/moves.txt") of $(grep -c . "$O/moves.txt")" $r
flow() { $P test/flow.py "$O/flow_$1.png" "$@" > "$O/flow_$1.txt" 2>&1; }
flow new 9000 90 & flow run 6000 60 & flow rush 9000 90 & flow pick 2500 60 & flow book 1800 60 127 7 & for j in $(jobs -p); do [ "$j" = "$camp" ] || wait "$j"; done
for m in new run rush pick book; do grep -q "'tiles': 0, 'palettes': 0, 'sprites': 0,.*'wild': 0,.*'over': 0,.*'torn': 0" "$O/flow_$m.txt" && ! grep -q 'does not fall' "$O/flow_$m.txt"; say "flow $m" $?; done
$P test/who.py "$O/who" > "$O/who.txt" 2>&1; r=$?; say "choose your soldier: $(grep -c '^ok' "$O/who.txt") of 8" $r
k=(); for i in 0 1 2 3 4 5 6 7; do $P test/save.py $i 8 > "$O/save$i.txt" 2>&1 & k+=($!); done; e=0; for j in "${k[@]}"; do wait "$j" || e=1; done; say "saves" $e
nice test/links.sh "$O/links" > "$O/links.txt" 2>&1; r=$?; say "two consoles: $(grep -l '^ok' "$O"/links/*.txt | wc -l | tr -d ' ') of 12" $r
fi
sum_() { awk '/pictures/ { n += $2; b += $(NF-0) } END { print n " pictures, " b " wrong" }' <(sed 's/ (at most.*//' "$1"); }
fine() { [ "$(grep -cE '^[sg][1-7]: [0-9]+ pictures,( [0-9]+ figures,)? wrong 0($| )' "$2")" = 14 ]; r=$?; say "$1: $(sum_ "$2")" $r; }
if [ $HALF = 2 ]; then for h in 0 1; do
  GORE=$((h+1)) $P test/ground.py s1-7,g1-7 2500 $h "$O/ground$h" > "$O/ground$h.txt" 2>&1 & a=$!; GORE=$((2-h)) $P test/figures.py s1-7,g1-7 2500 $h "$O/figures$h" > "$O/figures$h.txt" 2>&1 & b=$!; wait $a $b
  GORE=$((2-h)) SHAKE=1 SEG=$((h*2+3)) $P test/ground.py s1-7,g1-7 1500 $h "$O/shaken$h" > "$O/shaken$h.txt" 2>&1
  fine "ground, hard $h" "$O/ground$h.txt"; fine "shaken, hard $h" "$O/shaken$h.txt"; fine "figures, hard $h" "$O/figures$h.txt"
done
GORE=0 $P test/ground.py s1-7,g1-7 1200 0 "$O/dry" > "$O/dry.txt" 2>&1; fine "ground without blood" "$O/dry.txt"
for h in 0 1; do GORE=$((h+1)) $P test/war.py s1-7,g1-7 $h 0 9000 6 - ${SEEDS:-3} > "$O/war$h.txt" 2>&1; ! grep -q "'[a-z]*': [1-9]" <(grep -o '{[^}]*} *$' "$O/war$h.txt"); r=$?; say "the bot, hard $h" $r; grep -h ' of ' "$O/war$h.txt" | grep -v seed; done; fi
if [ -n "$camp" ]; then wait $camp; say "whole games" $?; grep -h '^ENDED\|^STUCK\|^time' build/camp?.txt; fi
exit $bad
