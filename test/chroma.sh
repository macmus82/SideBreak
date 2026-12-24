#!/bin/bash
# all stages and giants on the Chromatic's core, eight at a time (a few minutes). chroma.sh [frames] [first piece]; GORE=0, 1, 2: how much blood
cd "$(dirname "$0")/.."; n=${1:-240}; s=${2:-0}; O=${CH:-build}; mkdir -p "$O"; rm -f "$O"/ch_*.txt
for w in stage giant; do for a in 1 2 3 4 5 6 7; do echo "$a $w $n $O/ch_$w$a.png $s"; done; done | xargs -P ${J:-8} -L 1 sh -c 'nice build/venv/bin/python test/chroma.py "$@" > "${4%.png}.txt" 2>&1' x; tail -qn 1 "$O"/ch_*.txt | cut -c1-330
[ "$(grep -l clean "$O"/ch_*.txt | wc -l)" -eq 14 ]
