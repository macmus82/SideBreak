#!/bin/bash
# Two consoles at once: every stage, four giants, crystals up to 100 ppm apart, a pulled cable. links.sh [folder for pictures]
cd "$(dirname "$0")/.."; O=${1:-build/links}; mkdir -p "$O"; i=0
while read -r a; do i=$((i+1)); set -- $a; s=$1 p=$2 n=$3; shift 3; build/venv/bin/python test/link.py $s $p $n "$O/$i.png" "$@" > "$O/$i.txt" 2>&1 & done <<'L'
1 0 3000 stage=1
2 80 3000 stage=2 hard
3 -80 3000 stage=3
4 40 3000 stage=4 swap
5 0 3000 stage=5
6 100 3000 stage=6
7 -100 3000 stage=7
8 0 2400 stage=5 seg=99 god
9 50 2400 stage=2 seg=99 god
10 0 2400 stage=4 seg=99 god
11 0 2400 stage=7 seg=99 god
12 0 2000 stage=2 cut=900
L
wait; for j in $(seq $i); do echo "$j: $(grep -v '^linked' "$O/$j.txt" | tail -${LINES_:-3} | cut -c1-260)"; done; ! grep -L '^ok' "$O"/*.txt | grep .
