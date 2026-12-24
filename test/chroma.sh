#!/bin/bash
# all stages and giants on the Chromatic's core, eight at a time (a few minutes). chroma.sh [frames]
cd "$(dirname "$0")/.."; n=${1:-240}; rm -f build/ch_*.txt
for w in stage giant; do for a in 1 2 3 4 5 6 7; do echo "$a $w $n build/ch_$w$a.png"; done; done | xargs -P ${J:-8} -L 1 sh -c 'nice build/venv/bin/python test/chroma.py "$@" > build/ch_$2$1.txt 2>&1' x; tail -qn 1 build/ch_*.txt | cut -c1-330
[ "$(grep -l clean build/ch_*.txt | wc -l)" -eq 14 ]
