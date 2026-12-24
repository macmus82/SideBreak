#!/bin/bash
# Six whole games at once, from the title to an ending (a few minutes): Normal with slow and quick hands, and Hard. camp.sh [ROM]
cd "$(dirname "$0")/.."; cp "${1:-build/sidebreak.gbc}" build/camp.gbc
while read -r h k s; do nice build/venv/bin/python test/camp.py build/camp$s.png $h $k $s ${MOST:-260000} build/camp.gbc > build/camp$s.txt 2>&1 & done <<'L'
0 5 1
0 5 2
0 8 3
0 3 4
1 3 5
1 2 6
L
wait; for s in 1 2 3 4 5 6; do echo "== $s"; tail -n 3 build/camp$s.txt | cut -c1-900; done; [ "$(grep -l ^ENDED build/camp?.txt | wc -l)" -eq 6 ]
